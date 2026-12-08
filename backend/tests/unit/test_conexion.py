"""La conexión solo admite la base local (specs 0088 y 0091). .env ficticio y pg8000 falso: ni red ni .env real."""
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

from app.domain.errors import PlanError
from app.repositories import connection

CLAVE = "Cl4ve?Sec#reta"  # ficticia, con caracteres que rompen urlsplit
CODIFICADA = "Cl4ve%3FSec%23reta"
LOCAL = f"postgresql://postgres:{CODIFICADA}@127.0.0.1:5432/garmin"
REMOTA = f"postgresql://postgres.x:{CODIFICADA}@aws-0-eu.pooler.example.com:5432/postgres"


class ConexionTest(unittest.TestCase):
    def conectar(self, env, fallar=False):
        """(argumentos con los que se habría conectado, mensaje de error) con ese .env."""
        llamadas = []

        def falsa(**kw):
            llamadas.append(kw)
            if fallar:
                raise ConnectionError(f"no conecta a {kw['host']} con {kw['password']}")

        nativa = types.SimpleNamespace(Connection=falsa)
        with tempfile.TemporaryDirectory() as carpeta:
            Path(carpeta, ".env").write_text(env, encoding="utf-8")
            with mock.patch.object(connection, "ROOT", Path(carpeta)), mock.patch.dict(os.environ), \
                    mock.patch.dict(sys.modules, {"pg8000": types.SimpleNamespace(native=nativa), "pg8000.native": nativa}):
                os.environ.pop("GARMIN_DB_URL", None)
                try:
                    connection.conectar()
                    return llamadas, None
                except PlanError as e:
                    return llamadas, str(e)

    def test_los_hosts_de_loopback_conectan_sin_tls(self):
        for host in ("localhost", "127.0.0.1", "[::1]"):
            llamadas, error = self.conectar(f"GARMIN_DB_URL=postgresql://postgres:{CODIFICADA}@{host}:5432/garmin\n")
            self.assertIsNone(error)
            self.assertEqual((llamadas[0]["host"], llamadas[0]["password"]), (host.strip("[]"), CLAVE))
            self.assertNotIn("ssl_context", llamadas[0])

    def test_un_host_remoto_se_rechaza_antes_de_conectar(self):
        for url in (REMOTA, LOCAL.replace("127.0.0.1", "192.168.1.20"), LOCAL.replace("127.0.0.1", "localhost.example.com")):
            llamadas, error = self.conectar(f"GARMIN_DB_URL={url}\n")
            self.assertEqual(llamadas, [])
            self.assertIn("local", error)
            self.assertNotIn(CLAVE, error)
            self.assertNotIn(CODIFICADA, error)

    def test_la_variable_antigua_no_elige_destino(self):
        llamadas, error = self.conectar(f"SUPABASE_DB_URL={LOCAL}\n")
        self.assertEqual((llamadas, "falta GARMIN_DB_URL" in error), ([], True))
        llamadas, _ = self.conectar(f"SUPABASE_DB_URL={REMOTA}\nGARMIN_DB_URL={LOCAL}\n")
        self.assertEqual(llamadas[0]["host"], "127.0.0.1")

    def test_un_fallo_de_la_base_no_cambia_de_destino_ni_muestra_la_cadena(self):
        llamadas, error = self.conectar(f"GARMIN_DB_URL={LOCAL}\nSUPABASE_DB_URL={REMOTA}\n", fallar=True)
        self.assertEqual(len(llamadas), 1)
        self.assertEqual(error, "no se puede conectar con la base local (ConnectionError)")

    def test_una_cadena_mal_formada(self):
        llamadas, error = self.conectar("GARMIN_DB_URL=no-es-una-cadena\n")
        self.assertEqual(llamadas, [])
        self.assertIn("postgresql://", error)


if __name__ == "__main__":
    unittest.main()
