"""T015: la comparación de entrenamientos del dominio da lo mismo que ui/comparar.js (casos_comparar.json,
capturados con Node sobre actividades sintéticas)."""
import json
import unittest
from pathlib import Path

from app.domain.calculations import comparar as cm

CASOS = json.loads((Path(__file__).resolve().parents[1] / "golden" / "casos_comparar.json").read_text(encoding="utf-8"))
ACT = {a["activityId"]: a for a in CASOS["ACT"]}


class CompararTest(unittest.TestCase):
    def test_parejas_resultado_resumen_y_texto(self):
        for caso in CASOS["resultados"]:
            with self.subTest(i=caso["i"], j=caso["j"]):
                c = cm.comparar_actividades(ACT[caso["i"]], ACT[caso["j"]])
                self.assertEqual(c, caso["comparacion"])
                self.assertEqual(cm.resumen_comparacion(c), caso["resumen"])
                self.assertEqual(cm.texto_para_claude(c), caso["texto"])

    def test_seleccion(self):
        sel = []
        for paso, esperado in zip([1, 2, 1, 5, 3, 2, 7], CASOS["seleccion"]):
            r = ACT[paso]
            m = cm.marcar_comparar(sel, r)
            self.assertEqual({"id": paso, "sel": [x["activityId"] for x in m["sel"]], "aviso": m["aviso"]}, esperado)
            sel = m["sel"]

    def test_avisos_de_lista(self):
        for caso in CASOS["avisos"]:
            with self.subTest(L=caso["L"], sel=caso["sel"]):
                self.assertEqual(cm.aviso_comparar([ACT[i] for i in caso["L"]], [ACT[i] for i in caso["sel"]]), caso["aviso"])

    def test_formatos(self):
        for f in CASOS["fmt"]:
            with self.subTest(k=f["k"], v=f["v"]):
                self.assertEqual(cm.fmt_valor(f["k"], f["v"]), f["valor"])
                self.assertEqual(cm.fmt_dif(f["k"], f["v"]), f["dif"])
                self.assertEqual(cm.fmt_pct(None if f["v"] is None else f["v"] / 100), f["pct"])


if __name__ == "__main__":
    unittest.main()
