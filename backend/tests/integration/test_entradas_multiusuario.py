import unittest

from .entradas_sinteticas import cuentas_multiusuario


class Entradas(unittest.TestCase):
    def test_colisiones_y_aislamiento(self):
        cuentas = cuentas_multiusuario()
        a, b = cuentas["A"], cuentas["B"]
        self.assertNotEqual(a["subject"], b["subject"])
        self.assertEqual(a["plan"]["huella"], b["plan"]["huella"])
        self.assertEqual(a["actividades"][0]["id"], b["actividades"][0]["id"])
        self.assertNotEqual(a["actividades"][0]["nombre"], b["actividades"][0]["nombre"])
        self.assertIsNone(cuentas["nueva"]["plan"])
        self.assertEqual(cuentas["nueva"]["actividades"], [])
        a["actividades"].clear()
        self.assertTrue(cuentas_multiusuario()["A"]["actividades"])
