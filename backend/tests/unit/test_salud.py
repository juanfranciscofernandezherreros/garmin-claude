"""T015: recuperación, sincronización y pasos del dominio dan lo mismo que ui/salud.js
(casos_salud.json, capturados con Node antes del traslado)."""
import json
import unittest
from pathlib import Path

from app.domain.calculations import salud as sa

CASOS = json.loads((Path(__file__).resolve().parents[1] / "golden" / "casos_salud.json").read_text(encoding="utf-8"))
ENTRADA = CASOS["entrada"]


class RecuperacionTest(unittest.TestCase):
    def test_igual_que_recuperaciondatos(self):
        for caso in CASOS["recuperacion"]:
            with self.subTest(variante=caso["variante"], hoy=caso["hoy"]):
                self.assertEqual(sa.recuperacion_datos(ENTRADA["salud"][caso["variante"]], caso["hoy"]), caso["salida"])


class SincronizacionTest(unittest.TestCase):
    def test_igual_que_sincronizaciondatos(self):
        for caso in CASOS["sincronizacion"]:
            with self.subTest(variante=caso["variante"], hoy=caso["hoy"]):
                self.assertEqual(sa.sincronizacion_datos(caso["sync"], ENTRADA["stats"]["normal"], caso["hoy"]), caso["salida"])


class PasosTest(unittest.TestCase):
    def test_igual_que_pasosdatos(self):
        for caso in CASOS["pasos"]:
            with self.subTest(variante=caso["variante"], hoy=caso["hoy"]):
                self.assertEqual(sa.pasos_datos(ENTRADA["stats"][caso["variante"]], caso["hoy"]), caso["salida"])


if __name__ == "__main__":
    unittest.main()
