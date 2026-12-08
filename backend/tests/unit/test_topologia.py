"""T012: comprobar.py topologia detecta capas que faltan y un frontend que toca datos."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import comprobar


def _montar(raiz, capas=comprobar.CAPAS_BACKEND, js="fetch('/api/v1/dashboard')"):
    for capa in capas:
        (raiz / "backend" / "app" / capa).mkdir(parents=True)
    for nombre in ("pyproject.toml", "requirements.lock"):
        (raiz / "backend" / nombre).write_text("", encoding="utf-8")
    (raiz / "frontend" / "src").mkdir(parents=True)
    (raiz / "frontend" / "src" / "app.js").write_text(js, encoding="utf-8")


class TopologiaTest(unittest.TestCase):
    def comprobar(self, **montaje):
        with tempfile.TemporaryDirectory() as d:
            _montar(Path(d), **montaje)
            salida = io.StringIO()
            with contextlib.redirect_stdout(salida):
                return comprobar.topologia(d), salida.getvalue()

    def test_estructura_correcta(self):
        self.assertEqual(self.comprobar()[0], 0)

    def test_falta_una_capa(self):
        codigo, salida = self.comprobar(capas=comprobar.CAPAS_BACKEND[1:])
        self.assertEqual(codigo, 1)
        self.assertIn("backend/app/api", salida)

    def test_frontend_que_toca_la_base(self):
        codigo, salida = self.comprobar(js="const u = 'postgresql://x';")
        self.assertEqual(codigo, 1)
        self.assertIn("frontend/src/app.js", salida)


if __name__ == "__main__":
    unittest.main()
