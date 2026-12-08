"""T015e: el plan diario y la nutrición del dominio dan lo mismo que dayPlan() y nutDay() de ui/plan.js
(casos_dia.json, capturados con Node antes del traslado)."""
import json
import unittest
from pathlib import Path

from app.domain.calculations import plan_diario as pd

CASOS = json.loads((Path(__file__).resolve().parents[1] / "golden" / "casos_dia.json").read_text(encoding="utf-8"))


class HelpersJsTest(unittest.TestCase):
    def test_math_round_sube_los_medios(self):
        self.assertEqual(pd._redondeo_js(2.5), 3)
        self.assertEqual(pd._redondeo_js(-2.5), -2)
        self.assertEqual(pd._redondeo_js(2.4), 2)

    def test_tofixed_sube_el_empate(self):
        self.assertEqual(pd._un_decimal_js(2.25), 2.3)
        self.assertEqual(pd._un_decimal_js(1.05), 1.1)

    def test_parsefloat_con_coma_y_sufijo(self):
        self.assertEqual(pd._rkm({"distancia": "21,1K"}), 21.1)
        self.assertEqual(pd._rkm({"distancia": "10"}), 10)
        self.assertEqual(pd._rkm({"distancia": "sin cifra"}), 0)


class PlanDiarioTest(unittest.TestCase):
    def test_igual_que_dayplan(self):
        for nombre, caso in CASOS.items():
            with self.subTest(variante=nombre):
                plan = caso["plan"]
                M = pd.dia_plan(plan["weeks"], plan["races"], plan["dias"])
                self.assertEqual(M, caso["dias"])


class NutricionTest(unittest.TestCase):
    def test_igual_que_nutday(self):
        for nombre, caso in CASOS.items():
            plan = caso["plan"]
            textos = plan["textos"]
            with self.subTest(variante=nombre):
                for fecha, sesion in caso["dias"].items():
                    esperado = caso["nut"][fecha]
                    obtenido = pd.nut_dia(fecha, sesion, plan["weeks"], plan["races"],
                                          textos.get("sin_deficit"), textos.get("nutricion_diaria"))
                    self.assertEqual(obtenido, esperado, fecha)


if __name__ == "__main__":
    unittest.main()
