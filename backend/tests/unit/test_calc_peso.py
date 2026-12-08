"""T015d: casos del peso (límite de meta, umbral de cambio y referencia de 21 días)."""
import unittest

from app.domain.calculations import peso as p


class PesoTest(unittest.TestCase):
    def test_limite_es_el_entero_superior(self):
        self.assertEqual(p.limite_de_peso(70.0), 70)
        self.assertEqual(p.limite_de_peso(70.2), 71)

    def test_sin_mediciones(self):
        self.assertIsNone(p.cambio_de_peso([]))

    def test_sin_referencia_de_21_dias_no_hay_cambio(self):
        r = p.cambio_de_peso([{"fecha": "2026-12-01", "kg": 70.0}, {"fecha": "2026-12-07", "kg": 69.0}])
        self.assertIsNone(r["anterior"])
        self.assertIsNone(r["cambio"])
        self.assertIsNone(r["dias"])

    def test_umbral_de_02_kg(self):
        serie = [{"fecha": "2026-11-01", "kg": 70.0}, {"fecha": "2026-12-07", "kg": 69.85}]
        self.assertIsNone(p.cambio_de_peso(serie)["cambio"])
        serie[1]["kg"] = 69.7
        self.assertAlmostEqual(p.cambio_de_peso(serie)["cambio"], 0.3)

    def test_dias_entre_mediciones(self):
        serie = [{"fecha": "2026-11-01", "kg": 72.0}, {"fecha": "2026-12-07", "kg": 70.0}]
        self.assertEqual(p.cambio_de_peso(serie)["dias"], 36)


if __name__ == "__main__":
    unittest.main()
