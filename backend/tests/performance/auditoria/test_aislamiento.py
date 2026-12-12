"""T005: las guardas dicen que no cuando deben. Sin secretos ni configuración reales."""
import os
import socket
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from backend.tests.integration import pg_efimero
from backend.tests.performance.auditoria import RAIZ, aislamiento as a

HAY_POSTGRES = all(pg_efimero._programa(n) for n in ("initdb", "pg_ctl", "psql"))
BUENA = "postgresql://postgres:sin-clave@127.0.0.1:40000/auditoria"


class CadenaTest(unittest.TestCase):
    def test_la_buena_pasa(self):
        a.comprobar_url(BUENA, 40000)

    def test_las_malas_no(self):
        casos = {
            "ausente": ("", 40000),
            "host externo": ("postgresql://u:c@db.ejemplo.invalid:40000/auditoria", 40000),
            "base del usuario": ("postgresql://u:c@127.0.0.1:5432/garmin", 5432),
            "puerto del dashboard": ("postgresql://u:c@127.0.0.1:5182/auditoria", 5182),
            "otro puerto": (BUENA, 40001),
            "otra base": ("postgresql://u:c@127.0.0.1:40000/garmin", 40000),
            "sin puerto": ("postgresql://u:c@127.0.0.1/auditoria", 40000),
        }
        for nombre, (url, puerto) in casos.items():
            with self.subTest(nombre), self.assertRaises(a.SinAislamiento) as e:
                a.comprobar_url(url, puerto)
            self.assertNotIn("postgresql://", str(e.exception))

    def test_puerto_ocupado(self):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            s.listen()
            self.assertFalse(a.puerto_libre(s.getsockname()[1]))


class EntornoTest(unittest.TestCase):
    def test_no_hereda_cadenas_ni_tokens(self):
        heredado = {"PATH": "x", "GARMIN_DB_URL": "real-inventada", "GARMIN_USUARIO": "alguien",
                    "GARMINTOKENS": "sitio", "PGHOST": "otro", "PGPASSWORD": "secreto-inventado"}
        e = a.entorno_sintetico(BUENA, "carpeta", heredado)
        self.assertEqual(e["GARMIN_DB_URL"], BUENA)
        self.assertEqual(e["GARMIN_USUARIO"], a.USUARIO)
        self.assertEqual(e["GARMINTOKENS"], "carpeta")
        self.assertFalse([k for k in e if k.startswith("PG") and k != "PG_BIN"])


class VigilanteTest(unittest.TestCase):
    def test_no_abre_ficheros_privados(self):
        with tempfile.TemporaryDirectory() as carpeta:
            falso = Path(carpeta) / ".env"
            falso.write_text("inventado", encoding="utf-8")
            with a.vigilado():
                for ruta in (falso, RAIZ / ".env", RAIZ / ".garmin_tokens", RAIZ / "data" / "algo.json"):
                    with self.subTest(ruta.name), self.assertRaises(a.SinAislamiento):
                        open(ruta, encoding="utf-8")
            self.assertEqual(falso.read_text(encoding="utf-8"), "inventado")  # apagado, vuelve a leer

    def test_no_sale_a_la_red_ni_a_la_base_del_usuario(self):
        with a.vigilado():
            for destino in (("192.0.2.1", 80), ("127.0.0.1", 5432)):
                with self.subTest(destino), socket.socket() as s, self.assertRaises(a.SinAislamiento):
                    s.connect(destino)
            with self.assertRaises(a.SinAislamiento):
                socket.getaddrinfo("ejemplo.invalid", 443)

    def test_la_aplicacion_no_recurre_al_env(self):
        from app.repositories import connection
        with a.vigilado(), mock.patch.dict(os.environ, {}, clear=True), mock.patch.object(
                connection, "ROOT", Path(tempfile.gettempdir()) / "inexistente-0096"):
            self.assertEqual(connection.url_base(), "")


class LimpiezaTest(unittest.TestCase):
    def test_sin_programas_no_arranca_nada(self):
        orden = mock.Mock()
        with self.assertRaises(a.SinAislamiento):
            a.Instancia(orden=orden, programa=lambda _: None).__enter__()
        orden.assert_not_called()

    def test_si_falla_el_arranque_borra_su_carpeta_y_no_conecta(self):
        def orden(*args):
            if args[0] == "pg_ctl":
                raise RuntimeError("fallo inventado")

        instancia = a.Instancia(orden=orden, programa=lambda n: n)
        with mock.patch.object(a.Instancia, "conectar") as conectar, self.assertRaises(RuntimeError):
            instancia.__enter__()
        conectar.assert_not_called()
        self.assertFalse(instancia.carpeta.exists())


@unittest.skipUnless(HAY_POSTGRES, "no están los programas de PostgreSQL")
class InstanciaRealTest(unittest.TestCase):
    def test_crea_comprueba_rechaza_marca_ajena_y_limpia(self):
        antes = dict(os.environ)
        with a.Instancia() as i:
            carpeta, puerto = i.carpeta, i.puerto
            self.assertNotIn(puerto, a.PUERTOS_VEDADOS)
            with i.activa():
                from app.repositories import garmin_data
                self.assertEqual(garmin_data.leer_todo()["actividades"], [])
            buena, i.marca = i.marca, "marca-ajena"
            with self.assertRaises(a.SinAislamiento), i.activa():
                self.fail("no debía entrar")
            i.marca = buena
        self.assertEqual(dict(os.environ), antes)
        self.assertFalse(carpeta.exists())
        self.assertTrue(a.puerto_libre(puerto))

    def test_una_excepcion_dentro_tambien_limpia(self):
        with self.assertRaises(KeyError):
            with a.Instancia() as i:
                carpeta = i.carpeta
                raise KeyError("inventada")
        self.assertFalse(carpeta.exists())


if __name__ == "__main__":
    unittest.main()
