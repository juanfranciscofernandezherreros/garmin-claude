"""T030: lecturas y escrituras en la base, con un PostgreSQL desechable y datos inventados.

Repositorios y servicios del backend, los mismos que usan la API y app/cli.
"""
import contextlib
import io
import os
import unittest
from unittest import mock

from app.domain import plan_formato
from app.domain.errors import Conflicto, NoExiste, PlanError, ReglaIncumplida
from app.repositories import comidas, garmin_data, notas, training_plan
from app.services import plan_service
from app.services.bascula_service import Bascula
from app.services.peso_service import Pesos
from backend.tests.golden import referencia
from backend.tests.integration.pg_efimero import ESQUEMA, OTRO, BaseEfimera


def actividad(ident, **cambios):
    return {"activityId": ident, "activityName": f"Inventada {ident}", "startTimeLocal": "2026-12-01 10:00:00",
            "activityType": {"typeKey": "running"}, "distance": 5000.0, "duration": 1500.0, **cambios}


class DatosTest(BaseEfimera):
    def test_upsert_no_duplica(self):
        with garmin_data.BD() as bd:
            for _ in range(2):
                bd.guardar_diario("2026-12-01", "stats", {"totalSteps": 1})
                bd.guardar_actividad(actividad(1))
                bd.guardar_metrica("perfil", {"a": 1})
            self.assertIn(1, bd.ids_actividades())
            self.assertEqual(bd.dias_guardados("stats"), {"2026-12-01"})
            self.assertEqual(str(bd.ultimo_dia()), "2026-12-01")
        self.assertEqual(self.sql("SELECT count(*) FROM garmin.metricas WHERE nombre = 'perfil'")[0][0], 1)
        self.assertEqual(self.sql("SELECT count(*) FROM garmin.actividades WHERE id = 1")[0][0], 1)

    def test_el_detalle_se_completa_y_se_conserva(self):
        with garmin_data.BD() as bd:
            bd.guardar_actividad(actividad(2), detalle={"splits": 1, "exercise_sets": 2})
            bd.guardar_actividad(actividad(2, activityName="Otra"))
            bd.guardar_detalle(2, {"weather": 3}, quitar="exercise_sets")
            claves = {i: c for i, _, c in bd.claves_detalle()}
        self.assertEqual(claves[2], {"splits", "weather"})

    def test_cada_usuario_ve_y_toca_solo_lo_suyo(self):
        with garmin_data.BD() as bd:
            bd.guardar_actividad(actividad(3))
        with self.como(OTRO), garmin_data.BD() as bd:
            self.assertNotIn(3, bd.ids_actividades())
            # Spec 0106 (D04): el id es el de Garmin; otra cuenta puede tener el mismo sin tocar la del primero
            bd.guardar_actividad(actividad(3, activityName="Ajena"))
            self.assertIn(3, bd.ids_actividades())
            bd.borrar_actividad(3)
            self.assertNotIn(3, bd.ids_actividades())
        self.assertEqual(self.sql("SELECT nombre FROM garmin.actividades WHERE id = 3"), [["Inventada 3"]])

    def test_con_el_conjunto_de_conexiones_cada_usuario_sigue_viendo_solo_lo_suyo(self):
        """Spec 0096, P5-C: una conexión reutilizada no arrastra al usuario anterior ni deja nada a medias."""
        from app.repositories import connection
        connection.iniciar_conjunto(maximo=1)  # una sola: todas las consultas reutilizan la misma
        self.addCleanup(connection.cerrar_conjunto)
        with garmin_data.BD() as bd:
            bd.guardar_actividad(actividad(31))
            bd.poner_peso("2026-09-12", 70.0)
        for _ in range(3):
            with self.como(OTRO), garmin_data.BD() as bd:
                self.assertNotIn(31, bd.ids_actividades())
                bd.poner_peso("2026-09-12", 80.0)
            with garmin_data.BD() as bd:
                self.assertIn(31, bd.ids_actividades())
        filas = self.sql("SELECT u.username, p.kg FROM garmin.pesos p JOIN garmin.users u ON u.id = p.user_id "
                         "WHERE p.fecha = '2026-09-12' ORDER BY 1")
        self.assertEqual([(f[0], float(f[1])) for f in filas], [("otro", 80.0), ("prueba", 70.0)])

    def test_pesos_de_garmin_y_a_mano(self):
        composicion = lambda dias: {"startDate": "2026-11-01", "dateWeightList": [{"calendarDate": d, "weight": 70000} for d in dias]}
        with garmin_data.BD() as bd:
            bd.poner_peso("2026-11-10", 69.5)
            bd.guardar_composicion(composicion(["2026-11-02", "2026-11-03"]))
            bd.guardar_composicion(composicion(["2026-11-03"]))
        filas = self.sql("SELECT fecha::text, origen FROM garmin.pesos WHERE fecha >= '2026-11-01' AND fecha < '2026-12-01' ORDER BY 1, 2")
        self.assertEqual(filas, [["2026-11-03", "garmin"], ["2026-11-10", "manual"]])

    def test_bascula_completa_y_no_escribe_a_medias(self):
        with garmin_data.BD() as bd:
            bd.poner_bascula("2026-10-05", {"peso": 70.55})
            bd.poner_bascula("2026-10-05", {"grasa": 20.0})
            with self.assertRaises(Exception):
                bd.poner_bascula("2026-10-06", {"peso": 70.0, "grasa": 99.0})  # la base rechaza la grasa
        self.assertEqual(self.sql("SELECT peso::text, grasa::text FROM garmin.bascula WHERE fecha < '2026-11-01'"),
                         [["70.55", "20.0"]])
        self.assertEqual(self.sql("SELECT count(*) FROM garmin.pesos WHERE fecha BETWEEN '2026-10-01' AND '2026-10-31'")[0][0], 1)

    def test_si_se_cae_la_conexion_se_rehace_una_vez(self):
        with garmin_data.BD() as bd:
            bd.con.close()
            bd.guardar_metrica("tras-el-corte", {"a": 1})
        self.assertEqual(self.sql("SELECT count(*) FROM garmin.metricas WHERE nombre = 'tras-el-corte'")[0][0], 1)

    def test_leer_todo(self):
        with garmin_data.BD() as bd:
            bd.guardar_actividad(actividad(4), detalle={"splits": []})
            bd.registrar_carga({"diario": 1}, 1.234)
        todo = garmin_data.leer_todo()
        self.assertEqual(set(todo), {"actividades", "detalles", "diario", "metricas", "pesos", "bascula", "sync"})
        self.assertEqual(todo["detalles"][4], {"splits": []})
        self.assertIsNotNone(todo["sync"])
        with self.como(OTRO):
            self.assertEqual(garmin_data.leer_todo()["actividades"], [])

    def test_leer_todo_solo_lee_el_detalle_que_se_usa_y_el_completo_va_por_id(self):
        completo = {"splits": {"lapDTOs": []}, "hr_zones": None, "polyline": [[1, 2]] * 50, "ruido": "z" * 100}
        with garmin_data.BD() as bd:
            bd.guardar_actividad(actividad(5), detalle=completo)
            bd.guardar_actividad(actividad(6))
        todo = garmin_data.leer_todo()
        self.assertEqual(todo["detalles"][5], {"splits": {"lapDTOs": []}, "hr_zones": None})
        self.assertNotIn(6, todo["detalles"])
        self.assertEqual(garmin_data.leer_detalle_actividad(5), completo)
        self.assertIsNone(garmin_data.leer_detalle_actividad(6))
        with self.assertRaises(NoExiste):
            garmin_data.leer_detalle_actividad(999)
        with self.como(OTRO), self.assertRaises(NoExiste):
            garmin_data.leer_detalle_actividad(5)


class PesoTest(BaseEfimera):
    def test_pesos_y_bascula_por_usuario(self):
        pesos, bascula = Pesos(), Bascula()
        pesos.poner("2026-08-01", 70.44)
        self.assertEqual(pesos.listar(), [{"fecha": "2026-08-01", "origen": "manual", "kg": 70.4}])
        bascula.poner("2026-08-02", {"peso": 70.55})
        medida = bascula.poner("2026-08-02", {"grasa": 20})
        self.assertEqual((medida["peso"], medida["grasa"], medida["agua"]), (70.55, 20.0, None))
        self.assertEqual(len(pesos.listar()), 2)
        with self.como(OTRO):
            self.assertEqual((Pesos().listar(), Bascula().listar()), ([], []))
            with self.assertRaises(NoExiste):
                Pesos().borrar("2026-08-01")
        bascula.borrar("2026-08-02")
        self.assertEqual(len(pesos.listar()), 2)  # el pesaje a mano se conserva
        pesos.borrar("2026-08-01")
        pesos.borrar("2026-08-02")
        for mala in (lambda: pesos.poner("2099-01-01", 70), lambda: pesos.poner("2026-08-01", 5),
                     lambda: bascula.poner("2026-08-01", {}), lambda: bascula.poner("2026-08-01", {"grasa": 99})):
            self.assertRaises(ReglaIncumplida, mala)
        self.assertEqual(pesos.listar(), [])


class EsquemaTest(BaseEfimera):
    def test_volver_a_aplicar_el_esquema_conserva_las_filas(self):
        with garmin_data.BD() as bd:
            bd.guardar_actividad(actividad(10))
            bd.poner_bascula("2026-09-01", {"peso": 70.0})
        nota = notas.crear("2026-09-01", "Texto inventado")[0]
        tablas = ("actividades", "bascula", "pesos", "notas", "users")
        antes = {t: self.sql(f"SELECT count(*) FROM garmin.{t}")[0][0] for t in tablas}
        self.aplicar(ESQUEMA)
        for migracion in ("0060_bascula.sql", "0064_comidas.sql"):
            self.aplicar(ESQUEMA.parent / "migrations" / migracion)
        self.assertEqual({t: self.sql(f"SELECT count(*) FROM garmin.{t}")[0][0] for t in tablas}, antes)
        notas.borrar(nota["id"])

    def test_la_migracion_del_imc_conserva_las_mediciones(self):
        self.sql("ALTER TABLE garmin.bascula DROP COLUMN imc")
        self.sql("INSERT INTO garmin.bascula (user_id, fecha, peso, grasa) "
                 "SELECT min(id), DATE '2026-09-02', 70, 20 FROM garmin.users")
        consulta = "SELECT peso, grasa FROM garmin.bascula WHERE fecha = DATE '2026-09-02'"
        antes = self.sql(consulta)
        for _ in range(2):
            self.aplicar(ESQUEMA.parent / "migrations" / "0101_imc_bascula.sql")
        self.assertEqual(self.sql(consulta), antes)
        self.assertEqual(self.sql("SELECT imc FROM garmin.bascula WHERE fecha = DATE '2026-09-02'")[0][0], None)

    def test_el_esquema_no_pide_roles_externos(self):
        for fichero in [ESQUEMA, *(ESQUEMA.parent / "migrations").glob("*.sql")]:
            texto = fichero.read_text(encoding="utf-8")
            # Spec 0106: solo se nombran para quitarles todo permiso y únicamente si existen (IF EXISTS en pg_roles)
            texto = texto.replace("FOREACH rol IN ARRAY ARRAY['anon', 'authenticated'] LOOP", "")
            texto = "\n".join(linea.split("--")[0] for linea in texto.splitlines())
            self.assertNotRegex(texto, r"\b(anon|authenticated)\b", fichero.name)


class SinBaseTest(unittest.TestCase):
    def test_si_la_base_no_responde_no_se_prueba_otra(self):
        import socket
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            puerto = s.getsockname()[1]
        entorno = {"GARMIN_DB_URL": f"postgresql://postgres:Secreta@127.0.0.1:{puerto}/garmin",
                   "SUPABASE_DB_URL": "postgresql://x:Secreta@remoto.example.com:5432/postgres"}
        with mock.patch.dict(os.environ, entorno), self.assertRaises(PlanError) as error:
            garmin_data.leer_todo()
        self.assertIn("base local", str(error.exception))
        self.assertNotIn("Secreta", str(error.exception))


class ApuntesTest(BaseEfimera):
    def test_notas_y_comidas_por_usuario(self):
        nota = notas.crear("2026-12-01", "Texto inventado")[0]
        comida = comidas.crear("2026-12-01", 3, "Plato inventado")[0]
        with self.como(OTRO):
            self.assertEqual((notas.listar(), comidas.listar()), ([], []))
            self.assertEqual((notas.borrar(nota["id"]), comidas.borrar(comida["id"])), ([], []))
        self.assertEqual(notas.cambiar(nota["id"], "Cambiado")[0]["texto"], "Cambiado")
        self.assertEqual(comidas.cambiar(comida["id"], 5, "Cena")[0]["momento"], 5)
        self.assertEqual(len(notas.borrar(nota["id"])), 1)
        self.assertEqual(len(comidas.borrar(comida["id"])), 1)


def sembrar(prueba, plan):
    """Escribe el plan inventado directamente, como filas (seccion, clave, datos)."""
    import json
    filas = [("carreras", plan_formato.clave_de("carreras", c), c) for c in plan["carreras"]]
    filas += [("semanas", plan_formato.clave_de("semanas", w), w) for w in plan["semanas"]]
    for seccion in ("detalle", "dias", "textos"):
        filas += [(seccion, k, v) for k, v in plan[seccion].items()]
    for seccion, clave, datos in filas:
        prueba.sql("INSERT INTO garmin.plan (user_id, seccion, clave, datos) SELECT id, :s, :c, CAST(:d AS jsonb) "
                   "FROM garmin.users WHERE username = 'prueba'", s=seccion, c=clave, d=json.dumps(datos))


def plan_inventado():
    plan = referencia.plan_sintetico()
    plan["detalle"] = {"0": [["Paso", "Texto"]]}
    plan["dias"] = {"2099-03-03": {"t": "e", "label": "Rodaje inventado", "km": 5, "w": 0}}
    return plan


class PlanTest(BaseEfimera):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        sembrar(cls(), plan_inventado())

    def historial(self):
        return self.sql("SELECT operacion, seccion, clave FROM garmin.plan_historial ORDER BY id")

    def test_cambiar_y_borrar_dejan_historial(self):
        dia = {"t": "e", "label": "Otro rodaje", "km": 7, "w": 0}
        with contextlib.redirect_stdout(io.StringIO()):
            training_plan.cambiar("dias", "2099-03-04", dia)
            training_plan.cambiar("dias", "2099-03-04", {**dia, "km": 8})
            training_plan.cambiar("dias", "2099-03-04", {**dia, "km": 8})  # igual: ni escribe ni deja historial
            training_plan.cambiar("dias", "2099-03-04", borrar=True)
        suyo = [h for h in self.historial() if h[2] == "2099-03-04"]  # otras pruebas dejan el suyo
        self.assertEqual(suyo, [["UPDATE", "dias", "2099-03-04"], ["DELETE", "dias", "2099-03-04"]])
        self.assertNotIn("2099-03-04", training_plan.leer()["dias"])

    def test_un_plan_con_errores_no_se_escribe(self):
        antes = training_plan.leer()
        with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(PlanError):
            training_plan.cambiar("dias", "2099-03-05", {"t": "no-existe", "label": "x", "km": "mucho"})
        self.assertEqual(training_plan.leer(), antes)

    def test_dos_cambios_con_la_misma_version_solo_escriben_uno(self):
        leido = plan_service.leer()
        dia = {"t": "e", "label": "Rodaje con versión", "km": 6, "w": 0}
        nueva = plan_service.cambiar("dias", "2099-03-06", dia, leido["version"])["version"]
        self.assertEqual(plan_service.leer()["version"], nueva)
        with self.assertRaises(Conflicto):
            plan_service.cambiar("dias", "2099-03-06", {**dia, "km": 9}, leido["version"])
        self.assertEqual(training_plan.leer()["dias"]["2099-03-06"]["km"], 6)

    def test_borrar_con_version_y_una_entrada_que_no_existe(self):
        dia = {"t": "e", "label": "Rodaje que se borra", "km": 6, "w": 0}
        nueva = plan_service.cambiar("dias", "2099-03-07", dia, plan_service.leer()["version"])["version"]
        with self.assertRaises(Conflicto):
            plan_service.borrar("dias", "2099-03-07", "otra-version")
        nueva = plan_service.borrar("dias", "2099-03-07", nueva)["version"]
        self.assertNotIn("2099-03-07", training_plan.leer()["dias"])
        with self.assertRaises(NoExiste):
            plan_service.borrar("dias", "2099-03-07", nueva)

    def test_el_otro_usuario_no_tiene_plan(self):
        with self.como(OTRO), self.assertRaises(PlanError):
            training_plan.leer()


if __name__ == "__main__":
    unittest.main()
