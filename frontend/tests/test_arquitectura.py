"""Spec 0093 (T055): comprobar.py topologia vigila la web de React. Con proyectos inventados.

  .\\.venv\\Scripts\\python.exe -m unittest discover -s frontend/tests
"""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import comprobar  # noqa: E402


def errores(otros=(), **ficheros):
    with tempfile.TemporaryDirectory() as d:
        for nombre, codigo in dict(otros).items():
            (Path(d) / nombre).parent.mkdir(parents=True, exist_ok=True)
            (Path(d) / nombre).write_text(codigo, encoding="utf-8")
        for nombre, codigo in ficheros.items():
            ruta = Path(d) / "frontend" / "src" / f"{nombre.replace('__', '/')}.ts"
            ruta.parent.mkdir(parents=True, exist_ok=True)
            ruta.write_text(codigo, encoding="utf-8")
        return comprobar._arquitectura_react(Path(d))[0]


class ArquitecturaReactTest(unittest.TestCase):
    def test_una_web_ordenada(self):
        self.assertEqual(errores(features__hoy="import { pedir } from '@/api/client';",
                                 api__client="export const pedir = (u) => fetch(u);",
                                 components__charts__grafica="import * as e from 'echarts/core';"), [])

    def test_lo_que_no_se_admite(self):
        casos = {
            "solo usa la API": {"app__a": "const u = 'GARMIN_DB_URL';"},
            "HTML sin escapar": {"features__a": "el.innerHTML = texto;"},
            "dirección externa": {"features__a": "const u = 'https://ejemplo.com/x.js';"},
            "peticiones por su cuenta": {"features__a": "fetch('/x')"},
            "importa ECharts": {"features__a": "import * as e from 'echarts/core';"},
            "no depende de features": {"api__a": "import { b } from '@/features/b';", "features__b": ""},
            "dependencia circular": {"app__a": "import './b';", "app__b": "import { a } from './a';"},
        }
        for mensaje, ficheros in casos.items():
            with self.subTest(mensaje=mensaje):
                self.assertIn(mensaje, "\n".join(errores(**ficheros)))

    def test_la_web_anterior_no_se_usa(self):
        antigua = {"frontend/src/pages/hoy.js": ""}
        self.assertIn("web anterior", " ".join(errores(antigua, app__a="import '../pages/hoy.js';")))
        orden = {"backend/app/cli/servidor_local.py": "import ensamblar"}
        self.assertIn("monta frontend/montaje.py", " ".join(errores(orden)))


if __name__ == "__main__":
    unittest.main()
