"""Spec 0100: la ruta de «Sincronizar», sus defensas y su contrato, con dobles y sin red."""
import unittest
from datetime import date

from app.main import crear_app
from app.services.sincronizacion_plan import SincronizadorPlan
from backend.tests.contract.test_dashboard import llamar
from backend.tests.fixtures.plan_garmin import detalle, entrada
from backend.tests.unit.dobles_plan_garmin import GarminPlanFalso, RepoPlanMemoria

RUTA = "/api/v1/plan-garmin/sincronizacion"


class RutaPlanGarminTest(unittest.TestCase):
    def montar(self, **garmin):
        self.repo = RepoPlanMemoria()
        self.garmin = GarminPlanFalso(**garmin)
        sincronizador = SincronizadorPlan(self.repo, self.garmin, hoy=lambda: date(2099, 3, 1))
        self.app = crear_app(dashboard=lambda: {}, plan_garmin=sincronizador)

    def post(self, cuerpo, **cabeceras):
        estado, _, datos = llamar(self.app, "POST", RUTA, cuerpo, **cabeceras)
        return estado, datos

    def test_guarda_lo_del_calendario_desde_hoy(self):
        self.montar(calendario=[entrada("2099-02-27"), entrada("2099-03-05")], entrenamientos={"101": detalle()})
        estado, datos = self.post({})
        self.assertEqual((estado, datos["sesiones"], datos["sinGuardar"]), (200, 1, 0))
        (desde, _, sesiones, borrar), = self.repo.llamadas
        self.assertEqual((desde, borrar, sesiones[0]["fecha"], sesiones[0]["nombre"]),
                         ("2099-03-01", True, "2099-03-05", "Series"))

    def test_un_fallo_no_toca_la_base_ni_muestra_el_detalle(self):
        self.montar(get_scheduled_workouts=RuntimeError("detalle que no debe salir"))
        estado, datos = self.post({})
        self.assertGreaterEqual(estado, 400)
        self.assertNotIn("detalle que no debe salir", str(datos))
        self.assertEqual(self.repo.llamadas, [])

    def test_sin_la_cabecera_local_u_con_datos_en_la_peticion_no_se_acepta(self):
        self.montar()
        self.assertGreaterEqual(self.post({}, x_notas=None)[0], 400)
        self.assertGreaterEqual(self.post({"usuario": "otro"})[0], 400)
        self.assertEqual(self.garmin.conexiones, 0)


if __name__ == "__main__":
    unittest.main()
