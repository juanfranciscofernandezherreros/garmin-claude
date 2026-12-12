"""T015: el instrumento cuenta bien y nunca explica una escritura."""
import unittest

from backend.tests.performance.auditoria import aislamiento, sql
from backend.tests.performance.auditoria.test_aislamiento import HAY_POSTGRES


class FiltroTest(unittest.TestCase):
    def test_solo_lecturas(self):
        self.assertTrue(sql.es_lectura("SELECT id FROM garmin.notas WHERE user_id = :u"))
        self.assertTrue(sql.es_lectura("SELECT max(actualizado) FROM garmin.plan"))
        for mala in ("INSERT INTO garmin.notas VALUES (1)", "UPDATE garmin.pesos SET kg = 1", "DELETE FROM garmin.plan",
                     "SELECT 1; DELETE FROM garmin.plan", "SELECT nextval('x')", "SELECT * FROM t FOR UPDATE",
                     "BEGIN", "WITH x AS (DELETE FROM t RETURNING 1) SELECT * FROM x"):
            with self.subTest(mala):
                self.assertFalse(sql.es_lectura(mala))

    def test_la_huella_no_lleva_literales(self):
        h = sql.normalizar("SELECT *\n FROM t WHERE a = 'secreto inventado' AND b = 42 AND c = :c")
        self.assertEqual(h, "SELECT * FROM t WHERE a = '?' AND b = ? AND c = :c")


@unittest.skipUnless(HAY_POSTGRES, "no están los programas de PostgreSQL")
class InstrumentoTest(unittest.TestCase):
    def test_cuenta_una_consulta_conocida_y_se_quita_al_salir(self):
        import pg8000.native
        original = pg8000.native.Connection.run
        with aislamiento.Instancia() as i, i.activa():
            with sql.anotar() as r:
                con = i.conectar()
                con.run("SELECT generate_series(1, :n)", n=7)
                con.close()
            self.assertEqual((len(r.conexiones), len(r.consultas), r.consultas[0]["filas"]), (1, 1, 7))
            self.assertGreater(r.consultas[0]["ms"], 0)
            con = i.conectar()
            try:
                plan = sql.explicar(con, "SELECT generate_series(1, :n)", {"n": 7})
                self.assertGreaterEqual(plan["ejecucion_ms"], 0)
                with self.assertRaises(ValueError):
                    sql.explicar(con, "DELETE FROM garmin.notas", {})
            finally:
                con.close()
        self.assertIs(pg8000.native.Connection.run, original)


if __name__ == "__main__":
    unittest.main()
