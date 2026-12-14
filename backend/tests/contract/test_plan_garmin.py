"""Spec 0100 (T016, T022): las rutas, sus defensas y su contrato, con dobles en memoria y sin red."""
import unittest

from app.main import PlanGarmin, crear_app
from backend.tests.contract.test_dashboard import llamar
from backend.tests.fixtures.plan_garmin import DESDE, HASTA, detalle, entrada
from backend.tests.unit.dobles_plan_garmin import GarminPlanFalso, RegistroMemoria, RepoPlanMemoria

RAIZ = "/api/v1/plan-garmin"
INTERVALO = {"desde": DESDE, "hasta": HASTA}


class RutasPlanGarminTest(unittest.TestCase):
    def setUp(self):
        self.repo = RepoPlanMemoria()
        self.garmin = GarminPlanFalso(calendario=[entrada("2099-03-05")], entrenamientos={"101": detalle()})
        self.app = crear_app(dashboard=lambda: {}, plan_garmin=PlanGarmin(self.repo, RegistroMemoria(), self.garmin))

    def post(self, ruta, cuerpo, **cabeceras):
        estado, _, datos = llamar(self.app, "POST", f"{RAIZ}/{ruta}", cuerpo, **cabeceras)
        return estado, datos

    def test_descargar_dos_veces_no_duplica_ni_escribe(self):
        for _ in range(2):
            estado, datos = self.post("descarga", INTERVALO)
            self.assertEqual((estado, len(datos["sesiones"])), (200, 1))
        self.assertEqual(self.garmin.cliente.escrituras, [])
        self.assertNotIn("garmin_id", datos["sesiones"][0])

    def test_un_fallo_no_enseña_el_detalle_y_conserva_la_copia(self):
        self.post("descarga", INTERVALO)
        self.garmin.cliente.fallos["get_scheduled_workouts"] = RuntimeError("detalle que no debe salir")
        estado, datos = self.post("descarga", INTERVALO)
        self.assertGreaterEqual(estado, 400)
        self.assertNotIn("detalle que no debe salir", str(datos))
        self.assertEqual(len(self.repo.copia()), 1)

    def test_comparar_pide_una_descarga_y_no_llama_a_garmin(self):
        self.assertGreaterEqual(self.post("comparacion", INTERVALO)[0], 400)
        self.post("descarga", INTERVALO)
        conexiones = self.garmin.conexiones
        estado, datos = self.post("comparacion", INTERVALO)
        self.assertEqual((estado, [d["tipo"] for d in datos["diferencias"]]), (200, ["solo_garmin"]))
        self.assertEqual(self.garmin.conexiones, conexiones)

    def test_sin_la_cabecera_local_u_con_un_usuario_en_la_peticion_no_se_acepta(self):
        self.assertGreaterEqual(self.post("descarga", INTERVALO, x_notas=None)[0], 400)
        self.assertGreaterEqual(self.post("descarga", {**INTERVALO, "usuario": "otro"})[0], 400)
        self.assertEqual(self.garmin.conexiones, 0)

    def test_estado_vacio(self):
        estado, _, datos = llamar(self.app, "GET", f"{RAIZ}/estado")
        self.assertEqual((estado, datos["pendientes"], datos["inciertas"], datos["descarga"]), (200, 0, 0, None))


if __name__ == "__main__":
    unittest.main()
