"""T032: contrato de /plan y /sync. Sin red, sin base y sin Garmin: plan en memoria y ejecutor falso."""
import subprocess
import threading
import unittest

from app.domain import plan_formato as formato
from app.domain.errors import PlanError, PlanInvalido
from app.main import crear_app
from app.services import plan_service
from app.services.sync_launcher import Sincronizador
from backend.tests.contract.test_dashboard import SECRETO, llamar
from backend.tests.golden import referencia

VERSION_VIEJA = "0" * 64


class RepoMemoria:
    def __init__(self):
        plan = referencia.plan_sintetico()
        plan.setdefault("detalle", {})
        plan.setdefault("dias", {})
        self.plan, self.valido, self.falla = plan, True, None

    def leer(self):
        if self.falla:
            raise self.falla
        return self.plan

    resolver = staticmethod(formato.resolver)

    def es_valido(self, plan):
        print("detalle del validador que no debe salir")
        return self.valido

    def cambiar(self, seccion, clave, datos=None, borrar=False, validar=None, antes=None):
        if antes:
            antes(self.plan)
        nuevo = formato.aplicar(self.plan, seccion, clave, datos, borrar)
        if not validar(nuevo):
            raise PlanInvalido("el cambio deja el plan con errores de formato: no se ha escrito nada")
        self.plan = nuevo
        return nuevo


class ServicioPlan:
    def __init__(self, repo):
        self.repo = repo

    def leer(self):
        return plan_service.leer(self.repo)

    def cambiar(self, *args):
        return plan_service.cambiar(*args, repo=self.repo)

    def borrar(self, *args):
        return plan_service.borrar(*args, repo=self.repo)


def correcto(script, segundos):
    return 0, "Sync OK (7 días): 1 actividades nuevas\nActividad actualizada: 123 (nombre)\n", ""


class Base(unittest.TestCase):
    def setUp(self):
        self.repo, self.llamadas, self.ejecutor = RepoMemoria(), [], correcto

        def ejecutar(script, segundos):
            self.llamadas.append(script)
            return self.ejecutor(script, segundos)

        self.app = crear_app(plan=ServicioPlan(self.repo), sincronizar=Sincronizador(ejecutar))

    def pedir(self, metodo, ruta, cuerpo=None, **cabeceras):
        return llamar(self.app, metodo, "/api/v1/" + ruta, cuerpo, **cabeceras)

    def error(self, respuesta, estado):
        self.assertEqual(respuesta[0], estado, respuesta[2])
        self.assertEqual(set(respuesta[2]), {"code", "message", "request_id", "field_errors"})
        self.assertNotIn("secreto", str(respuesta[2]))
        return respuesta[2]

    def cambio(self, **otros):
        version = self.pedir("GET", "plan")[2]["version"]
        return {"expected_version": version, "seccion": "dias", "clave": "2099-03-04",
                "datos": {"t": "e", "label": "Inventado", "km": 5, "w": 0}, **otros}


class PlanTest(Base):
    def test_leer(self):
        estado, _, cuerpo = self.pedir("GET", "plan")
        self.assertEqual(estado, 200)
        self.assertEqual(set(cuerpo), {"version", "plan"})
        self.assertEqual(tuple(cuerpo["plan"]), formato.SECCIONES)

    def test_cambiar_devuelve_la_version_nueva(self):
        peticion = self.cambio()
        estado, _, cuerpo = self.pedir("PATCH", "plan", peticion)
        self.assertEqual(estado, 200, cuerpo)
        self.assertNotEqual(cuerpo["version"], peticion["expected_version"])
        self.assertEqual(cuerpo["version"], self.pedir("GET", "plan")[2]["version"])

    def test_version_vieja_da_409_sin_escribir(self):
        antes = self.repo.plan
        self.error(self.pedir("PATCH", "plan", self.cambio(expected_version=VERSION_VIEJA)), 409)
        self.assertIs(self.repo.plan, antes)

    def test_plan_con_errores_da_400_sin_escribir(self):
        peticion, antes = self.cambio(), self.repo.plan
        self.repo.valido = False
        self.error(self.pedir("PATCH", "plan", peticion), 400)
        self.assertIs(self.repo.plan, antes)

    def test_clave_que_no_cuadra_da_400(self):
        self.error(self.pedir("PATCH", "plan", self.cambio(seccion="semanas", clave="9", datos={"n": 1})), 400)

    def test_peticion_mal_formada_da_422(self):
        for otros in ({"seccion": "otra"}, {"datos": None}, {"borrar": True}, {"expected_version": ""}, {"clave": ""}):
            with self.subTest(otros=otros):
                self.error(self.pedir("PATCH", "plan", self.cambio(**otros)), 422)

    def test_no_se_puede_borrar(self):
        self.error(self.pedir("DELETE", "plan"), 405)

    def test_sin_base_da_503(self):
        self.repo.falla = PlanError("no se puede conectar con la base local (InterfaceError)")
        self.error(self.pedir("GET", "plan"), 503)

    def test_defensas(self):
        self.error(self.pedir("PATCH", "plan", self.cambio(), origin="http://otro.example"), 403)


class SyncTest(Base):
    def test_lanza_los_dos_programas_y_devuelve_solo_recuentos(self):
        estado, _, cuerpo = self.pedir("POST", "sync")
        self.assertEqual((estado, cuerpo), (200, {"estado": "ok", "resumen": "Sync OK (7 días): 1 actividades nuevas"}))
        self.assertEqual(self.llamadas, ["garmin_sync.py", "garmin_details.py"])

    def test_no_admite_datos(self):
        for cuerpo in ({"borrar_eliminadas": True}, {"desde": "2026-01-01"}, {"tokens": "x"}):
            with self.subTest(cuerpo=cuerpo):
                self.error(self.pedir("POST", "sync", cuerpo), 422)
        self.assertEqual(self.llamadas, [])

    def test_solo_post_y_solo_local(self):
        self.error(self.pedir("GET", "sync"), 405)
        self.error(self.pedir("POST", "sync", x_notas=None), 403)
        self.assertEqual(self.llamadas, [])

    def test_los_fallos_no_ensenan_la_salida(self):
        self.ejecutor = lambda script, s: (1, SECRETO, f"Error: no se puede conectar con la base {SECRETO}")
        cuerpo = self.error(self.pedir("POST", "sync"), 503)
        self.assertEqual(cuerpo["message"], "No se puede guardar en la base: comprueba la conexión y vuelve a intentarlo.")
        self.assertEqual(self.llamadas, ["garmin_sync.py"])

    def test_si_tarda_se_corta(self):
        def tarda(script, segundos):
            raise subprocess.TimeoutExpired(script, segundos)
        self.ejecutor = tarda
        self.assertIn("10 minutos", self.error(self.pedir("POST", "sync"), 503)["message"])

    def test_una_sola_a_la_vez(self):
        dentro, seguir = threading.Event(), threading.Event()

        def lenta(script, segundos):
            dentro.set()
            seguir.wait(10)
            return correcto(script, segundos)

        self.ejecutor = lenta
        primera = threading.Thread(target=self.pedir, args=("POST", "sync"))
        primera.start()
        try:
            self.assertTrue(dentro.wait(10))
            self.error(self.pedir("POST", "sync"), 409)
        finally:
            seguir.set()
            primera.join(10)
        self.assertEqual(self.pedir("POST", "sync")[0], 200)


if __name__ == "__main__":
    unittest.main()
