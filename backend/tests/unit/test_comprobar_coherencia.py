"""Spec 0095 (A-03): `comprobar.py coherencia` usa el dominio Python con un plan sintético, sin Node ni ui/*.js."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import comprobar

PLAN = Path(comprobar.ROOT) / "ci" / "plan_ficticio.json"


def _ejecutar(plan):
    with tempfile.TemporaryDirectory() as d:
        ruta = Path(d) / "plan.json"
        ruta.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()) as salida:
            codigo = comprobar.coherencia(str(ruta))
    return codigo, salida.getvalue()


class ComprobarCoherenciaTest(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(PLAN.read_text(encoding="utf-8"))

    def test_el_plan_ficticio_es_coherente(self):
        codigo, _ = _ejecutar(self.plan)
        self.assertEqual(codigo, 0)

    def test_detecta_una_fase_sin_color(self):
        self.plan["semanas"][0]["fase"] = "Inventada"
        codigo, salida = _ejecutar(self.plan)
        self.assertEqual(codigo, 1)
        self.assertIn("no tiene color", salida)

    def test_no_usa_node_ni_ui(self):
        fuente = Path(comprobar.__file__).read_text(encoding="utf-8")
        cuerpo = fuente[fuente.index("def coherencia("):fuente.index("def comparar(")]
        self.assertNotIn("comprobar_coherencia.js", cuerpo)
        self.assertNotIn("subprocess", cuerpo)


if __name__ == "__main__":
    unittest.main()
