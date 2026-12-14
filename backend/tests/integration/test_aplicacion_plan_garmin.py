"""Spec 0100 (T031): aplicar de extremo a extremo con los repositorios reales, una base efímera y Garmin simulado."""
import json
import uuid
from datetime import date

from app.domain.errors import Conflicto
from app.repositories import plan_garmin as repo_plan
from app.repositories import sincronizacion_plan as repo_registro
from app.services.comparacion_plan_garmin import Comparador
from app.services.descarga_plan_garmin import Descargador
from app.services.sincronizacion_plan import SincronizadorPlan
from backend.tests.fixtures.plan_garmin import DESDE, HASTA, detalle, entrada, pasos
from backend.tests.integration.pg_efimero import BaseEfimera
from backend.tests.unit.dobles_plan_garmin import GarminPlanFalso

TABLAS = ("plan_garmin_operaciones", "plan_garmin_diferencias", "plan_garmin_copia", "plan_garmin_descargas",
          "plan_sesiones")


class AplicacionTest(BaseEfimera):
    def setUp(self):
        for tabla in TABLAS:
            self.sql(f"DELETE FROM garmin.{tabla}")

    def montar(self, **garmin):
        self.garmin = GarminPlanFalso(**garmin)
        self.sincronizador = SincronizadorPlan(repo_plan, repo_registro, self.garmin)
        Descargador(repo_plan, self.garmin).descargar(date.fromisoformat(DESDE), date.fromisoformat(HASTA))
        return Comparador(repo_plan, repo_registro).comparar(DESDE, HASTA)["diferencias"]

    def sesion_local(self, fecha, nombre="Rodaje"):
        self.sql("INSERT INTO garmin.plan_sesiones (id, user_id, clave, origen_id, fecha, contenido, estado, fase, "
                 "garmin_id, huella) SELECT CAST(:i AS UUID), id, gen_random_uuid(), gen_random_uuid(), CAST(:f AS DATE), "
                 "CAST(:c AS JSONB), 'programado', 'resuelta', 'manual-sin-garmin', :h FROM garmin.users WHERE username = 'prueba'",
                 i=str(uuid.uuid4()), f=fecha, c=json.dumps({"nombre": nombre, "deporte": "carrera", "pasos": pasos()}),
                 h=str(uuid.uuid4()))

    def aplicar_todo(self, diferencias, decisiones):
        preparada = self.sincronizador.preparar([(d["id"], decisiones[d["tipo"]]) for d in diferencias
                                                 if d["tipo"] in decisiones])
        return preparada, self.sincronizador.confirmar(
            [o["id"] for o in preparada["operaciones"]], preparada["escriturasGarmin"], True)["operaciones"]

    def test_confirmacion_parcial_en_las_dos_direcciones_y_sin_repetir(self):
        self.sesion_local("2099-03-03")
        diferencias = self.montar(calendario=[entrada("2099-03-05")], entrenamientos={"101": detalle()})
        self.assertEqual(sorted(d["tipo"] for d in diferencias), ["solo_garmin", "solo_local"])
        self.assertEqual(self.garmin.cliente.escrituras, [])

        preparada, hechas = self.aplicar_todo(diferencias, {"solo_garmin": "conservar_garmin"})
        self.assertEqual((preparada["escriturasGarmin"], [o["estado"] for o in hechas]), (0, ["aplicada"]))
        self.assertEqual(self.sql("SELECT count(*) FROM garmin.plan_sesiones")[0][0], 2)
        self.assertEqual(self.garmin.cliente.escrituras, [])
        with self.assertRaises(Conflicto):
            self.sincronizador.confirmar([o["id"] for o in hechas], 0, True)

    def test_una_sesion_borrada_se_puede_volver_a_crear_desde_garmin(self):
        def montar():
            return self.montar(calendario=[entrada("2099-03-05")], entrenamientos={"101": detalle()})

        def filas():
            return self.sql("SELECT count(*) FROM garmin.plan_sesiones")[0][0]

        self.aplicar_todo(montar(), {"solo_garmin": "conservar_ambas"})
        self.assertEqual(filas(), 1)
        self.sql("DELETE FROM garmin.plan_sesiones")
        self.aplicar_todo(montar(), {"solo_garmin": "conservar_garmin"})
        self.assertEqual(filas(), 1)
        self.assertEqual(self.garmin.cliente.escrituras, [])

    def test_cancelar_en_el_plan_borra_la_fila(self):
        self.sesion_local("2099-03-03")
        self.aplicar_todo(self.montar(), {"solo_local": "cancelar"})
        self.assertEqual(self.sql("SELECT count(*) FROM garmin.plan_sesiones")[0][0], 0)
        self.assertEqual(self.garmin.cliente.escrituras, [])

    def test_lo_incierto_bloquea_la_sesion(self):
        self.sesion_local("2099-03-03")
        diferencias = self.montar(upload_workout=TimeoutError())
        _, hechas = self.aplicar_todo(diferencias, {"solo_local": "conservar_plan"})
        self.assertEqual(hechas[0]["estado"], "incierta")
        otra = self.sincronizador.preparar([(diferencias[0]["id"], "conservar_plan")])
        self.assertEqual(otra["operaciones"], [])
        self.assertTrue(otra["bloqueos"])
