"""T015c: coach() con las variantes de forma, recuperación y predicción da lo mismo que antes del traslado.

casos_coach.json se capturó con el código anterior (backend/tests/golden/capturar_coach.py). Si cambia a
propósito un texto o un cálculo, se regenera con su spec, nunca para que esta prueba pase.
"""
import json
import unittest
from pathlib import Path

from backend.tests.golden import capturar_coach as cc

GUARDADOS = json.loads((Path(__file__).resolve().parents[1] / "golden" / "casos_coach.json").read_text(encoding="utf-8"))


class CoachEquivalenciaTest(unittest.TestCase):
    def test_cada_variante_igual_que_antes(self):
        for nombre, cambio in cc.variantes().items():
            with self.subTest(variante=nombre):
                self.assertEqual(cc.ejecutar(cambio), GUARDADOS[nombre])

    def test_las_variantes_son_distintas(self):
        firmas = {json.dumps(v, sort_keys=True) for v in GUARDADOS.values()}
        self.assertGreater(len(firmas), 10, "las variantes deben ejercitar ramas distintas")


if __name__ == "__main__":
    unittest.main()
