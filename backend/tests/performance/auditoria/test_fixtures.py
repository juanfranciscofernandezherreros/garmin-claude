"""T007: los datos inventados son deterministas, del tamaño pedido, coherentes y el dashboard los acepta."""
import json
import unittest
from datetime import date

from backend.tests.performance.auditoria import aislamiento, fixtures
from backend.tests.performance.auditoria.test_aislamiento import HAY_POSTGRES

HOY = date(2026, 12, 10)


class GeneradorTest(unittest.TestCase):
    def test_misma_semilla_mismo_hash_y_otra_semilla_u_otra_fecha_otro(self):
        h = lambda **k: fixtures.manifiesto(fixtures.generar(100, **k))["hash"]
        self.assertEqual(h(semilla=96, hoy=HOY), h(semilla=96, hoy=HOY))
        self.assertNotEqual(h(semilla=96, hoy=HOY), h(semilla=97, hoy=HOY))
        self.assertNotEqual(h(semilla=96, hoy=HOY), h(semilla=96, hoy=date(2026, 12, 11)))

    def test_cardinalidades_y_coherencia(self):
        for n in fixtures.TAMANOS[:3]:
            with self.subTest(n=n):
                c = fixtures.generar(n, hoy=HOY)
                ids = [a["id"] for a in c["actividades"]]
                self.assertEqual(len(ids), n)
                self.assertEqual(len(set(ids)), n)
                self.assertEqual(len(c["diario"]), fixtures.dias_de(n) * 10)
                for a in c["actividades"]:
                    self.assertEqual(a["id"], a["datos"]["activityId"])
                    self.assertLessEqual(a["datos"]["startTimeLocal"][:10], HOY.isoformat())
                    fuerza = a["datos"]["activityType"]["typeKey"] == "strength_training"
                    detalle = json.loads(a["detalle"])
                    self.assertEqual("exercise_sets" in detalle, fuerza)
                    self.assertEqual(len(detalle["series"]["activityDetailMetrics"]), fixtures.PUNTOS_SERIE)

    def test_los_dos_tamanos_grandes_cuadran(self):
        for n in fixtures.TAMANOS[3:]:
            with self.subTest(n=n):
                self.assertEqual(fixtures.dias_de(n), fixtures.DIAS_DE[n])


@unittest.skipUnless(HAY_POSTGRES, "no están los programas de PostgreSQL")
class CargaTest(unittest.TestCase):
    def test_se_carga_y_el_dashboard_sale_solo_con_el_usuario_activo(self):
        conjunto = fixtures.generar(100)
        with aislamiento.Instancia() as i:
            fixtures.cargar(i, conjunto)
            fixtures.cargar(i, conjunto)  # repetir deja lo mismo
            with i.activa():
                from app.repositories import garmin_data, notas, training_plan
                from app.services import dashboard_service
                self.assertEqual(len(garmin_data.leer_todo()["actividades"]), 100)
                self.assertTrue(training_plan.es_valido(training_plan.leer()))
                self.assertEqual(len(notas.listar()), len(conjunto["notas"]))  # sin la del otro usuario
                r = dashboard_service.respuesta()
                self.assertEqual(len(r.data), 100)
                self.assertIsNotNone(r.plan["coach"])

    def test_una_base_vacia_da_el_error_previsto(self):
        with aislamiento.Instancia() as i, i.activa():
            from app.domain.errors import ErrorDashboard
            from app.services import dashboard_service
            with self.assertRaises(ErrorDashboard):
                dashboard_service.respuesta()


if __name__ == "__main__":
    unittest.main()
