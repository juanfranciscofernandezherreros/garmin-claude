"""P18 (T091, T094): el detector de subárboles idénticos entre dos respuestas."""
import unittest

from backend.tests.performance.auditoria import duplicidad


class DuplicidadTest(unittest.TestCase):
    GRANDE = {"serie": list(range(100)), "texto": "x" * 50}

    def test_encuentra_el_subarbol_comun_y_no_cuenta_los_anidados(self):
        a = {"uno": self.GRANDE, "otro": 1}
        b = {"copia": {"dentro": self.GRANDE}, "suelto": 2}
        r = duplicidad.comparar(a, b, minimo=100)
        self.assertEqual([(c["ruta_a"], c["ruta_b"]) for c in r["coincidencias"]], [("/uno", "/copia/dentro")])
        self.assertEqual(r["redundantes"], r["coincidencias"][0]["bytes"])
        self.assertLessEqual(r["redundantes"], r["bytes_b"])

    def test_los_valores_pequenos_no_son_duplicidad(self):
        r = duplicidad.comparar({"a": [0, 1], "f": {"x": "2026-01-01"}}, {"b": [0, 1], "f": {"x": "2026-01-01"}})
        self.assertEqual(r["coincidencias"], [])

    def test_igual_contenido_con_otro_orden_de_claves_coincide(self):
        a, b = {"k": {"b": list(range(80)), "a": 1}}, {"z": {"a": 1, "b": list(range(80))}}
        self.assertEqual(len(duplicidad.comparar(a, b, minimo=50)["coincidencias"]), 1)

    def test_distinto_no_coincide(self):
        self.assertEqual(duplicidad.comparar({"k": list(range(100))}, {"k": list(range(1, 101))}, 50)["coincidencias"], [])


if __name__ == "__main__":
    unittest.main()
