"""T015a: la salida de construir() con datos sintéticos no cambia sin querer (spec 0089, decisión §6).

Si cambia a propósito (un cálculo corregido con su spec), regenera con referencia.py y revisa el diff.
"""
import json
import unittest
from pathlib import Path

from backend.tests.golden import referencia


class ReferenciaTest(unittest.TestCase):
    def test_salida_igual_a_la_referencia(self):
        guardada = json.loads(referencia.SALIDA.read_text(encoding="utf-8"))
        actual = referencia.construir_referencia()
        self.assertEqual(actual, guardada, "el dashboard calcula otra cosa que la referencia")

    def test_es_determinista(self):
        self.assertEqual(referencia.construir_referencia(), referencia.construir_referencia())


if __name__ == "__main__":
    unittest.main()
