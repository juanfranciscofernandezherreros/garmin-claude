"""Spec 0096, P6-B: copia y restauración en un clúster efímero con datos inventados. Nada fuera de la carpeta temporal."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from app.cli import copia
from app.domain.errors import PlanError
from app.repositories import connection
from backend.tests.integration.pg_efimero import BaseEfimera


class CopiaTest(BaseEfimera):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.carpeta = Path(d.name)
        self.sql("INSERT INTO garmin.pesos (user_id, fecha, kg, origen) SELECT id, '2026-01-02', 70, 'manual' "
                 "FROM garmin.users WHERE username = 'prueba' ON CONFLICT DO NOTHING")

    def test_crear_verificar_y_restaurar_en_otra_base(self):
        fichero = copia.crear(self.carpeta)
        self.assertTrue(fichero.name.startswith("garmin-") and fichero.suffix == ".dump")
        self.assertGreater(copia.verificar(fichero), 0)
        self.sql("SELECT 1")  # la base activa sigue ahí, sin tocar
        datos = connection.partes_url(connection.url_base())
        copia._ejecutar("psql", ["-c", "CREATE DATABASE restaurada"], datos, "postgres")
        self.assertEqual(copia.restaurar(fichero, "restaurada"), 2)
        codigo, salida = copia._ejecutar("psql", ["-At", "-c", "SELECT count(*) FROM garmin.pesos"], datos, "restaurada")
        self.assertEqual((codigo, salida.strip()), (0, "1"))
        with self.assertRaises(PlanError):  # ya no está vacía
            copia.restaurar(fichero, "restaurada")

    def test_no_restaura_sobre_la_base_activa(self):
        fichero = copia.crear(self.carpeta)
        with self.assertRaises(PlanError):
            copia.restaurar(fichero, "garmin")

    def test_rechaza_una_carpeta_dentro_del_proyecto(self):
        with self.assertRaises(PlanError):
            copia.crear(connection.ROOT / "data")

    def test_una_copia_danada_o_vacia_se_detecta(self):
        fichero = copia.crear(self.carpeta)
        roto = self.carpeta / "roto.dump"
        roto.write_bytes(fichero.read_bytes()[:50])
        vacio = self.carpeta / "vacio.dump"
        vacio.write_bytes(b"")
        for f in (roto, vacio, self.carpeta / "no-existe.dump"):
            with self.subTest(f.name), self.assertRaises(PlanError):
                copia.verificar(f)

    def test_la_orden_no_escribe_la_contrasena(self):
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            codigo = copia.main(["crear", str(self.carpeta)])
        self.assertEqual(codigo, 0)
        self.assertNotIn("sin-clave", salida.getvalue())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(copia.main([]), 2)
            self.assertEqual(copia.main(["verificar", str(self.carpeta / "nada")]), 1)


class SinLoopbackTest(unittest.TestCase):
    def test_otro_host_se_rechaza(self):
        with self.assertRaises(PlanError):
            copia.crear(tempfile.gettempdir(), url="postgresql://u:c@10.0.0.5:5432/garmin")


if __name__ == "__main__":
    unittest.main()
