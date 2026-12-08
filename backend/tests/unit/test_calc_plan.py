"""T015b: el cálculo del plan del dominio da lo mismo que el código anterior (casos_plan.json, capturados antes del traslado)."""
import json
import unittest
from datetime import date
from pathlib import Path

from app.domain.calculations import plan as cp

CASOS = json.loads((Path(__file__).resolve().parents[1] / "golden" / "casos_plan.json").read_text(encoding="utf-8"))
ZONAS = [{}, {"2026-12-02": {"t": "l"}}, {"2026-12-02": {"t": "q"}, "2026-12-05": {"t": "l"}},
         {"2026-12-03": {"t": "q"}, "2026-12-04": {"t": "q"}, "2026-12-06": {"t": "l"}}]
SEMANAS = [{"lunes": "2026-11-30", "clave": "series"}, {"lunes": "2026-11-30", "clave": "Mié: series de 1000"},
           {"lunes": "2026-11-30", "clave": "Lun: rodaje"}, {"lunes": "2026-11-30", "clave": "Vie: tempo"},
           {"lunes": "2026-12-07", "clave": "Dom: fondo"}]


class KmDeCarreraTest(unittest.TestCase):
    def test_igual_que_antes(self):
        for etiqueta, esperado in CASOS["km"].items():
            with self.subTest(etiqueta=etiqueta):
                self.assertEqual(cp.km_de_carrera(etiqueta), esperado)

    def test_coma_y_punto(self):
        self.assertEqual(cp.km_de_carrera("21,1"), cp.km_de_carrera("21.1"))


class FechaTest(unittest.TestCase):
    def test_igual_que_antes(self):
        for entrada, esperado in CASOS["fecha"].items():
            with self.subTest(entrada=entrada):
                self.assertEqual(cp.fecha_de(entrada).isoformat(), esperado)

    def test_devuelve_date(self):
        self.assertIsInstance(cp.fecha_de("2026-12-01T18:00:00Z"), date)


class PlanTest(unittest.TestCase):
    def test_tirada_larga_igual_que_antes(self):
        i = 0
        for dias in ZONAS:
            for s in SEMANAS:
                caso = CASOS["larga"][i]
                with self.subTest(zona=dias, semana=s["clave"]):
                    self.assertEqual(cp.dia_de_tirada_larga({**s, "larga": 12}, {"dias": dias}).isoformat(), caso["resultado"])
                i += 1

    def test_sesion_clave_igual_que_antes(self):
        i = 0
        for dias in ZONAS:
            for s in SEMANAS:
                caso = CASOS["clave"][i]
                with self.subTest(zona=dias, clave=s["clave"]):
                    self.assertEqual(cp.sesion_clave(s, {"dias": dias}), (caso["dia"], caso["texto"]))
                i += 1


if __name__ == "__main__":
    unittest.main()
