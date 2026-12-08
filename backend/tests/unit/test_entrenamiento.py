"""T015d: los cálculos de actividades del dominio (ventanas, kilómetros, zonas y serie de volumen)."""
import unittest
from datetime import date

from app.domain.calculations import entrenamiento as en


def act(dia, metros, actividad_id=1, tipo="running"):
    return {"startTimeLocal": f"{dia}T08:00:00", "distance": metros, "activityId": actividad_id, "type": tipo}


class EsCarreraTest(unittest.TestCase):
    def test_carreras_y_no_carreras(self):
        self.assertTrue(en.es_carrera("running"))
        self.assertTrue(en.es_carrera("trail_running"))
        self.assertTrue(en.es_carrera("otro_running"))
        self.assertFalse(en.es_carrera("cycling"))


class VentanasTest(unittest.TestCase):
    def test_dentro_de_incluye_hoy_y_excluye_lo_anterior(self):
        hoy = date(2026, 12, 8)
        acts = [act("2026-11-10", 1000), act("2026-11-11", 1000), act("2026-12-08", 1000)]
        self.assertEqual([r["startTimeLocal"][:10] for r in en.dentro_de(acts, hoy, 28)], ["2026-11-11", "2026-12-08"])

    def test_km_entre_excluye_el_final(self):
        acts = [act("2026-12-01", 1000), act("2026-12-08", 2000)]
        self.assertEqual(en.km_entre(acts, date(2026, 12, 1), date(2026, 12, 8)), 1)

    def test_km_desde(self):
        acts = [act("2026-12-01", 1000), act("2026-12-08", 2500)]
        self.assertEqual(en.km_desde(acts, date(2026, 12, 2)), 2.5)


class ZonasTest(unittest.TestCase):
    def test_suma_solo_zonas_1_a_5(self):
        det = {1: {"zones": [[1, 600], [2, 300], [6, 999], [5, 100]]}, 2: {"zones": [[3, 200]]}}
        zs, total = en.zonas_en_ventana([act("2026-12-08", 1, 1), act("2026-12-08", 1, 2)], det)
        self.assertEqual(zs, [600, 300, 200, 0, 100])
        self.assertEqual(total, 1200)

    def test_sin_detalle_da_cero(self):
        zs, total = en.zonas_en_ventana([act("2026-12-08", 1, 7)], {})
        self.assertEqual((zs, total), ([0, 0, 0, 0, 0], 0))


class SerieVolumenTest(unittest.TestCase):
    def test_doce_semanas_con_reales_y_plan(self):
        lunes = date(2026, 12, 7)
        acts = [act("2026-12-08", 5000)]
        serie = en.serie_volumen(acts, lunes, {"2026-12-07": 20})
        self.assertEqual(len(serie), 12)
        self.assertEqual(serie[7], ["2026-12-07", 5.0, 20])
        self.assertEqual(serie[-1][1], None)


if __name__ == "__main__":
    unittest.main()
