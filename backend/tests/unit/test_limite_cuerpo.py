"""Spec 0096, P5-D: el límite del cuerpo se decide con la longitud declarada, antes de leerlo."""
import unittest

from app.main import cuerpo_aceptable


class LimiteCuerpoTest(unittest.TestCase):
    def test_longitudes(self):
        self.assertTrue(cuerpo_aceptable("0", None))
        self.assertTrue(cuerpo_aceptable("20000", None))
        self.assertFalse(cuerpo_aceptable("20001", None))
        self.assertFalse(cuerpo_aceptable("99999999999", None))
        self.assertFalse(cuerpo_aceptable("-1", None))
        self.assertFalse(cuerpo_aceptable("abc", None))

    def test_sin_longitud(self):
        self.assertTrue(cuerpo_aceptable(None, None))      # sin cuerpo
        self.assertFalse(cuerpo_aceptable(None, "chunked"))  # troceado: no se sabe cuándo parar


if __name__ == "__main__":
    unittest.main()
