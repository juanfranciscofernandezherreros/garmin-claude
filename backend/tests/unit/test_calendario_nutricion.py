"""T015e: el calendario de comidas y la comida de cada día del dominio dan lo mismo que las de
ui/nutricion.js (casos_calendario.json, capturados con Node antes del traslado)."""
import json
import unittest
from pathlib import Path

from app.domain.calculations import nutricion as nu
from app.domain.calculations.plan_diario import dia_plan

GOLDEN = Path(__file__).resolve().parents[1] / "golden"
CASOS = json.loads((GOLDEN / "casos_calendario.json").read_text(encoding="utf-8"))
REF = json.loads((GOLDEN / "referencia.json").read_text(encoding="utf-8"))["PL"]


class CalendarioNutricionTest(unittest.TestCase):
    def test_igual_que_calendarionutricion(self):
        for hoy, caso in CASOS.items():
            with self.subTest(hoy=hoy):
                M = dia_plan(REF["weeks"], REF["races"], REF["dias"])
                ctx = (REF["weeks"], REF["races"], REF["textos"].get("sin_deficit"), REF["textos"].get("nutricion_diaria"))
                self.assertEqual(nu.calendario_nutricion(hoy, M, hoy, ctx), caso["calendario"])

    def test_comida_de_cada_dia_igual_que_comidadeldia(self):
        for hoy, caso in CASOS.items():
            with self.subTest(hoy=hoy):
                M = dia_plan(REF["weeks"], REF["races"], REF["dias"])
                ctx = (REF["weeks"], REF["races"], REF["textos"].get("sin_deficit"), REF["textos"].get("nutricion_diaria"))
                for k, esperado in caso["comidas"].items():
                    self.assertEqual(nu.comida_del_dia(k, M, hoy, ctx), esperado, k)


if __name__ == "__main__":
    unittest.main()
