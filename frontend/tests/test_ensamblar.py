"""Montaje de la página (spec 0089, T019 y T020). Sin red, sin base y sin datos.

  .\.venv\Scripts\python.exe -m unittest discover -s frontend/tests
"""
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from frontend import ensamblar  # noqa: E402


class MontajeTest(unittest.TestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.dist = Path(carpeta.name)

    def leer(self, nombre):
        return (self.dist / nombre).read_text(encoding="utf-8")

    def test_la_pagina_conectada_no_lleva_datos(self):
        ensamblar.construir_dist(self.dist)
        html = self.leer("index.html")
        self.assertIsNone(re.search(r"__[A-Z]+__", html))
        for ident in ("dj", "xj", "pj"):
            self.assertIn(f'<script id="{ident}" type="application/json"></script>', html)
        for nombre in re.findall(r'<script src="([^"]+)"', html):
            self.assertTrue((self.dist / nombre).is_file(), nombre)
        for nombre in ensamblar.CONECTADO:
            self.assertTrue((self.dist / nombre).is_file(), nombre)
        # La lógica de ui/ entra en el código de la página: no queda ninguna marca sin cambiar
        self.assertIsNone(re.search(r"/\*__\w+_JS__\*/", self.leer("pagina.js")))

    def test_la_api_solo_puede_estar_en_este_ordenador(self):
        ensamblar.construir_dist(self.dist, origen_api="http://127.0.0.1:6000")
        self.assertIn('"http://127.0.0.1:6000"', self.leer("config.js"))
        for mala in ("http://example.test:5182", "https://127.0.0.1:5182", "http://127.0.0.1:5182/x"):
            with self.assertRaises(ValueError):
                ensamblar.construir_dist(self.dist, origen_api=mala)

    def test_las_diez_pestanas(self):
        self.assertEqual(len(re.findall(r'<button data-t="\w+"', ensamblar.plantilla().split("<script")[0])), 10)


if __name__ == "__main__":
    unittest.main()
