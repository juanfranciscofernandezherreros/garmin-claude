"""P19 (T083-T084): la conversión de números a como los escribe JavaScript es igual que la de siempre."""
import math
import random
import unittest
from collections import OrderedDict

from app.services.proyeccion_vistas import _como_json_de_js as nueva


def referencia(o):
    """La implementación anterior a la spec 0096, tal cual."""
    if isinstance(o, dict):
        return {str(k): referencia(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [referencia(v) for v in o]
    if isinstance(o, float):
        if math.isnan(o) or math.isinf(o):
            return None
        return int(o) if o.is_integer() else o
    return o


class Flotante(float):
    pass


class EquivalenciaTest(unittest.TestCase):
    def igual(self, valor):
        a, b = nueva(valor), referencia(valor)
        self.assertEqual(a, b)
        self.assertEqual(repr(a), repr(b))  # 1 y 1.0 no son iguales para el contrato aunque == lo diga

    def test_casos_limite(self):
        for v in (None, True, False, 0, -3, 2.0, -0.0, 2.5, 1e300, 1e16, float("nan"), float("inf"), -float("inf"),
                  "texto", "", [], {}, (), [1.0, (2.0, 3.5)], {1: 2.0, "a": [None, float("nan")], (1, 2): 4.0},
                  Flotante(3.0), OrderedDict(a=1.0), {"x": {"y": {"z": [1.0, 2.5, float("inf")]}}}):
            with self.subTest(repr(v)[:40]):
                self.igual(v)

    def test_no_cambia_bool_ni_int_aunque_sean_enteros(self):
        r = nueva([True, 1, 1.0])
        self.assertEqual([type(x) for x in r], [bool, int, int])

    def test_estructuras_aleatorias_y_grandes(self):
        azar = random.Random(96)

        def generar(prof):
            k = azar.randrange(8 if prof < 4 else 5)
            if k == 0:
                return azar.choice([0.0, 1.5, -2.0, float("nan"), float("inf"), 1e20])
            if k == 1:
                return azar.randrange(-5, 5)
            if k == 2:
                return azar.choice(["", "a", None, True])
            if k == 3:
                return {azar.choice(["a", "b", 1, 2.0, (1, 2)]): generar(prof + 1) for _ in range(azar.randrange(4))}
            if k == 4:
                return [generar(prof + 1) for _ in range(azar.randrange(5))]
            if k == 5:
                return tuple(generar(prof + 1) for _ in range(azar.randrange(4)))
            return azar.random() * 100
        for _ in range(300):
            self.igual(generar(0))
        self.igual([{"v": float(i), "w": i / 3} for i in range(5000)])


if __name__ == "__main__":
    unittest.main()
