"""T015: artículos y barras del resumen del dominio dan lo mismo que ui/articulos.js y ui/resumen.js
(casos_articulos.json, capturados con Node sobre el plan sintético)."""
import json
import unittest
from pathlib import Path

from app.domain.calculations import articulos as ar
from app.domain.calculations import resumen as rs
from app.domain.calculations.plan_diario import dia_plan

GOLDEN = Path(__file__).resolve().parents[1] / "golden"
CASOS = json.loads((GOLDEN / "casos_articulos.json").read_text(encoding="utf-8"))
REF = json.loads((GOLDEN / "referencia.json").read_text(encoding="utf-8"))["PL"]
LISTA = CASOS["ARTICULOS"]
SAL = CASOS["salida"]
M = dia_plan(REF["weeks"], REF["races"], {**REF["dias"], **{
    "2099-03-03": {"t": "l", "label": "Tirada larga de prueba", "km": 14, "w": 0},
    "2099-03-11": {"t": "q", "label": "Series de prueba", "km": 8, "w": 0}}})


class ArticulosTest(unittest.TestCase):
    def test_orden(self):
        self.assertEqual([a["id"] for a in ar.articulos(LISTA)], [a["id"] for a in SAL["articulos"]])

    def test_vistas(self):
        for a in LISTA:
            with self.subTest(id=a["id"]):
                self.assertEqual(ar.articulo_vista(LISTA, a["id"], M), SAL["vistas"][a["id"]])
        self.assertIsNone(ar.articulo_vista(LISTA, "no-existe", M))
        self.assertEqual(ar.dias_que_encajan("Tirada larga", None, M), SAL["diasQueEncajan"]["tirada"])


class VolBarrasTest(unittest.TestCase):
    def test_igual_que_volbarras(self):
        for nombre, vol in CASOS["VOLS"].items():
            with self.subTest(variante=nombre):
                self.assertEqual(rs.vol_barras(vol), SAL["volBarras"][nombre])


if __name__ == "__main__":
    unittest.main()
