"""P14 (T067, T070): prueba de no necesidad de cambiar la huella: una conexión, dos consultas y se devuelve siempre."""
import unittest
from unittest import mock

from app.domain.errors import PlanError
from app.repositories import connection, huella


class Con:
    def __init__(self, fallo=False):
        self.consultas, self.cerrada, self.fallo = [], False, fallo

    def run(self, sql, **kw):
        self.consultas.append(sql)
        if self.fallo and "count(*)" in sql:
            raise ConnectionError("x")
        return [[1]] if "users" in sql else [["0/", "0/", "0/", "0/", "0/", "0/", None]]

    def close(self):
        self.cerrada = True


class HuellaTest(unittest.TestCase):
    def test_una_conexion_y_dos_consultas_cubren_todas_las_tablas(self):
        con = Con()
        with mock.patch.object(connection, "conectar", return_value=con) as c, \
                mock.patch.object(connection, "_variable", return_value=""):
            r = huella.leer()
        self.assertEqual(c.call_count, 1)
        self.assertEqual(len(con.consultas), 2)  # usuario + una sola consulta con todas las tablas
        for t in huella.TABLAS:
            self.assertIn(f"garmin.{t}", con.consultas[1])
        self.assertTrue(con.cerrada)
        self.assertEqual(r[0], 1)

    def test_con_fallo_de_base_se_devuelve_y_el_error_no_lleva_datos(self):
        con = Con(fallo=True)
        with mock.patch.object(connection, "conectar", return_value=con), \
                mock.patch.object(connection, "_variable", return_value=""):
            with self.assertRaises(PlanError) as e:
                huella.leer()
        self.assertTrue(con.cerrada)


if __name__ == "__main__":
    unittest.main()
