"""Spec 0100: «Sincronizar» con el repositorio real, una base efímera y Garmin simulado."""
from datetime import date

from app.repositories import plan_garmin as repo
from app.repositories import training_plan
from app.services.sincronizacion_plan import SincronizadorPlan
from backend.tests.fixtures.plan_garmin import detalle, entrada, pasos
from backend.tests.integration.pg_efimero import BaseEfimera
from backend.tests.unit.dobles_plan_garmin import GarminPlanFalso


class SincronizacionTest(BaseEfimera):
    def setUp(self):
        self.sql("DELETE FROM garmin.plan_sesiones")

    def sincronizar(self, *entradas, **detalles):
        garmin = GarminPlanFalso(calendario=entradas, entrenamientos=detalles.get("detalles", {"101": detalle()}))
        return SincronizadorPlan(repo, garmin, hoy=lambda: date(2099, 3, 1)).sincronizar()

    def nombres(self):
        return [(s["fecha"], s["nombre"]) for s in training_plan.leer_sesiones()]

    def test_crea_no_duplica_actualiza_y_borra_lo_que_ya_no_esta(self):
        self.assertEqual(self.sincronizar(entrada("2099-03-05"))["creadas"], 1)
        repetida = self.sincronizar(entrada("2099-03-05"))
        self.assertEqual((repetida["creadas"], repetida["actualizadas"], repetida["borradas"]), (0, 0, 0))
        cambio = self.sincronizar(entrada("2099-03-05"), detalles={"101": detalle("Cuestas")})
        self.assertEqual((cambio["actualizadas"], self.nombres()), (1, [("2099-03-05", "Cuestas")]))
        self.assertEqual(self.sincronizar()["borradas"], 1)
        self.assertEqual(self.sql("SELECT count(*) FROM garmin.plan_sesiones")[0][0], 0)

    def test_lo_de_hoy_y_lo_pasado_se_mantiene_aunque_ya_no_este_en_garmin(self):
        self.sincronizar(entrada("2099-03-01"), entrada("2099-03-05", programacion_id=502))
        garmin = GarminPlanFalso()
        dias_despues = SincronizadorPlan(repo, garmin, hoy=lambda: date(2099, 3, 5)).sincronizar()
        self.assertEqual(dias_despues["borradas"], 0)
        self.assertEqual([f for f, _ in self.nombres()], ["2099-03-01", "2099-03-05"])

    def test_dos_entrenamientos_iguales_el_mismo_dia_salen_los_dos(self):
        self.sincronizar(entrada("2099-03-05"), entrada("2099-03-05", garmin_id=102, programacion_id=502),
                         detalles={"101": detalle("A", pasos()), "102": detalle("B", pasos())})
        self.assertEqual(sorted(self.nombres()), [("2099-03-05", "A"), ("2099-03-05", "B")])
