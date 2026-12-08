"""T015e: la vista de Nutrición del dominio da lo mismo que nutricionVista() de ui/nutricion.js
(casos_nutricion.json, capturados con Node antes del traslado). También prueba el formato en español."""
import json
import unittest
from pathlib import Path

from app.domain.calculations import nutricion as nu
from app.domain.calculations.formato_es import fR, fecha_corta, numero_es

GOLDEN = Path(__file__).resolve().parents[1] / "golden"
CASOS = json.loads((GOLDEN / "casos_nutricion.json").read_text(encoding="utf-8"))
REF = json.loads((GOLDEN / "referencia.json").read_text(encoding="utf-8"))["PL"]


class FormatoEsTest(unittest.TestCase):
    def test_numeros(self):
        self.assertEqual(numero_es(2460), "2460")
        self.assertEqual(numero_es(12345), "12.345")
        self.assertEqual(numero_es(0.25, 1), "0,3")
        self.assertEqual(numero_es(70.4, 1, agrupar=False), "70,4")

    def test_fecha_corta(self):
        self.assertEqual(fecha_corta("2099-03-09"), "9 mar 99")
        self.assertEqual(fecha_corta("2026-09-01 00:00"), "1 sept 26")

    def test_fr(self):
        self.assertEqual(fR(70.0), "70")
        self.assertEqual(fR(70.4), "70,4")
        self.assertEqual(fR(None), "–")


class NutricionVistaTest(unittest.TestCase):
    def test_igual_que_nutricionvista(self):
        for hoy, esperado in CASOS.items():
            with self.subTest(hoy=hoy):
                obtenido = nu.nutricion_vista(
                    hoy, REF["weight"]["series"], REF["weight"]["profile"], REF["stats"],
                    REF["weeks"], REF["races"], REF["dias"], REF["textos"])
                self.assertEqual(obtenido, esperado)


if __name__ == "__main__":
    unittest.main()
