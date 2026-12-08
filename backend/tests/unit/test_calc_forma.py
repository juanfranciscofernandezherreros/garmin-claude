"""T015c: casos límite de recuperación y forma (listas vacías, una sola medición)."""
import unittest
from datetime import date

from app.domain.calculations import forma as f
from app.domain.calculations.util import media

HOY = date(2026, 12, 8)


class UtilTest(unittest.TestCase):
    def test_media_ignora_nulos(self):
        self.assertEqual(media([2, None, 4]), 3)

    def test_media_vacia_es_none(self):
        self.assertIsNone(media([]))
        self.assertIsNone(media([None]))


class FormaTest(unittest.TestCase):
    def test_sueno_sin_registros(self):
        r = f.sueno_recientes([])
        self.assertEqual((r["horas"], r["media"], r["cortas"], r["puntos"], r["sin_datos"]), ([], None, 0, None, 0))

    def test_sueno_cuenta_noches_cortas_y_sin_datos(self):
        h14 = [{"sueno_h": 5.5, "sueno_pts": 60}, {"sueno_h": 7.0, "sueno_pts": 80}, {"sueno_h": None, "sueno_pts": None}]
        r = f.sueno_recientes(h14)
        self.assertEqual(r["cortas"], 1)
        self.assertEqual(r["sin_datos"], 1)
        self.assertAlmostEqual(r["media"], 6.25)

    def test_vfc_sin_estado(self):
        self.assertIsNone(f.vfc_reciente([{"vfc_estado": None}]))

    def test_pulso_con_pocos_datos(self):
        self.assertEqual(f.pulso_reposo([{"fc_reposo": 50}]), (50, None))

    def test_vo2_una_medicion_no_tiene_tendencia(self):
        self.assertIsNone(f.tendencia_vo2([{"fecha": "2026-12-01", "valor": 50}], HOY))

    def test_prediccion_sin_media_no_existe(self):
        self.assertIsNone(f.prediccion_media([{"fecha": "2026-12-01", "media": None}], HOY))

    def test_prediccion_compara_con_hace_90_dias(self):
        pred = [{"fecha": "2026-08-01", "media": 6600}, {"fecha": "2026-12-01", "media": 6200}]
        self.assertEqual(f.prediccion_media(pred, HOY), {"media": 6200, "diferencia": 400})


if __name__ == "__main__":
    unittest.main()
