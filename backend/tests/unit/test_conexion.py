"""La conexión solo admite la base local o la de Amplify con TLS (specs 0088, 0091 y 0103). .env ficticio, pg8000 y
CLI de AWS falsos: ni red, ni AWS, ni .env real."""
import json
import os
import ssl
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
TOKEN = "token-ficticio-de-prueba"


class ConexionTest(unittest.TestCase):
    def setUp(self):
        connection._token.update(clave=None, datos=None, hasta=0.0)
        # Ninguna prueba ejecuta la CLI de AWS real: si alguna lo intenta sin su simulación, falla.
        def prohibida(*_, **__):
            raise AssertionError("una prueba ha intentado ejecutar un programa real")
        for objeto, nombre in ((connection.subprocess, "run"), (connection, "_firmar_y_enviar")):
            parche = mock.patch.object(objeto, nombre, prohibida)
            parche.start()
            self.addCleanup(parche.stop)

    def conectar(self, env, fallar=False, veces=1):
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
                for v in ("GARMIN_DB_URL", "GARMIN_DB_MODO", "GARMIN_AMPLIFY_APP", "GARMIN_AMPLIFY_ENV", *connection.RELE,
                          connection.RAMA):
                    os.environ.pop(v, None)
                try:
                    for _ in range(veces):
                        connection.conectar()
                    return llamadas, None
                except PlanError as e:
                    return llamadas, str(e)

    # ---------------------------------------------------------------- modo amplify (spec 0103, T042)
    def amplify(self, respuesta=None, codigo=0, env="GARMIN_DB_MODO=amplify\n", **kw):
        """Conecta en modo amplify con una CLI de AWS simulada. Devuelve (conexiones, error, órdenes de la CLI)."""
        ordenes = []
        datos = {"host": "garmin-claude.db.amplify.app", "port": 5432, "user": "amplify_admin", "database": "amplify",
                 "token": TOKEN, "expiresAt": "2999-01-01T00:00:00Z"}
        if respuesta is not None:
            datos = respuesta

        def ejecutar(orden, **_):
            ordenes.append(orden)
            salida = datos if isinstance(datos, str) else json.dumps({"data": datos})
            return types.SimpleNamespace(returncode=codigo, stdout=salida, stderr=f"fallo con {TOKEN}")

        with mock.patch.object(connection.subprocess, "run", ejecutar), \
                mock.patch.object(connection.shutil, "which", lambda _: "aws"):
            llamadas, error = self.conectar(env, **kw)
        return llamadas, error, ordenes

    def test_amplify_conecta_con_tls_verificado_y_el_token_de_la_cli(self):
        llamadas, error, ordenes = self.amplify()
        self.assertIsNone(error)
        kw = llamadas[0]
        self.assertEqual((kw["host"], kw["user"], kw["database"], kw["password"]),
                         ("garmin-claude.db.amplify.app", "amplify_admin", "amplify", TOKEN))
        self.assertTrue(kw["ssl_context"].check_hostname)
        self.assertEqual(kw["ssl_context"].verify_mode, ssl.CERT_REQUIRED)
        self.assertEqual(ordenes[0][1:], ["amplifygen3", "db", "token", "--app", "garmin-claude", "--env", "production",
                                         "--output", "json"])

    def test_amplify_reutiliza_el_token_mientras_vale(self):
        llamadas, error, ordenes = self.amplify(veces=3)
        self.assertEqual((len(llamadas), len(ordenes), error), (3, 1, None))

    def test_amplify_ignora_la_cadena_local_y_elige_app_y_entorno(self):
        env = f"GARMIN_DB_MODO=amplify\nGARMIN_DB_URL={LOCAL}\nGARMIN_AMPLIFY_APP=otra\nGARMIN_AMPLIFY_ENV=preview\n"
        llamadas, error, ordenes = self.amplify(env=env)
        self.assertIsNone(error)
        self.assertEqual(llamadas[0]["host"], "garmin-claude.db.amplify.app")
        self.assertIn("otra", ordenes[0])
        self.assertIn("preview", ordenes[0])

    def test_amplify_rechaza_un_host_que_no_es_de_amplify(self):
        for host in ("evil.example.com", "garmin.db.amplify.app.evil.com", "127.0.0.1", "x.backend.amplify.app"):
            respuesta = {"host": host, "port": 5432, "user": "u", "database": "d", "token": TOKEN,
                         "expiresAt": "2999-01-01T00:00:00Z"}
            llamadas, error, _ = self.amplify(respuesta)
            self.assertEqual(llamadas, [], host)
            self.assertIn("db.amplify.app", error)

    def test_amplify_sin_sesion_de_aws_avisa_sin_mostrar_nada_de_la_cli(self):
        llamadas, error, _ = self.amplify(codigo=1)
        self.assertEqual(llamadas, [])
        self.assertIn("aws login", error)
        self.assertNotIn(TOKEN, error)

    def test_amplify_respuesta_rara_o_fallo_al_conectar_no_muestran_el_token(self):
        for rara in ("no es json", {"host": "garmin-claude.db.amplify.app"}):
            llamadas, error, _ = self.amplify(rara)
            self.assertEqual(llamadas, [])
            self.assertIn("no se entiende", error)
        llamadas, error, _ = self.amplify(fallar=True)
        self.assertEqual(error, "no se puede conectar con la base de Amplify (ConnectionError)")
        self.assertNotIn(TOKEN, error)

    def test_un_modo_desconocido_se_rechaza(self):
        llamadas, error = self.conectar(f"GARMIN_DB_MODO=remota\nGARMIN_DB_URL={REMOTA}\n")
        self.assertEqual(llamadas, [])
        self.assertIn("GARMIN_DB_MODO", error)

    def test_amplify_no_admite_nombres_de_app_raros(self):
        llamadas, error, ordenes = self.amplify(env="GARMIN_DB_MODO=amplify\nGARMIN_AMPLIFY_APP=--debug x\n")
        self.assertEqual((llamadas, ordenes), ([], []))
        self.assertIn("no son válidos", error)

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


ARN = "arn:aws:amplifygen3:eu-north-1:000000000000:app/garmin-claude/environment/production/branch/production"
RELE = {"GARMIN_DB_MODO": "amplify", "AMPLIFY_DATABASE_HOST": "rele-ficticio.db.amplify.app",
        "AMPLIFY_DATABASE_PORT": "5432", "AMPLIFY_DATABASE_NAME": "amplify", "AMPLIFY_BACKEND_BRANCH_ARN": ARN}


class ReleTest(unittest.TestCase):
    """Spec 0103, D2 (T049): en Lambda el token lo da AWS Sign-In por SigV4, no la CLI. Firma y red simuladas."""

    def setUp(self):
        connection._token.update(clave=None, datos=None, hasta=0.0)
        def prohibida(*_, **__):
            raise AssertionError("una prueba ha intentado llamar a AWS o a un programa real")
        for objeto, nombre in ((connection.subprocess, "run"), (connection, "_firmar_y_enviar")):
            parche = mock.patch.object(objeto, nombre, prohibida)
            parche.start()
            self.addCleanup(parche.stop)
        entorno = mock.patch.dict(os.environ, RELE)
        entorno.start()
        self.addCleanup(entorno.stop)
        self.envios = []

    def enviar(self, estado=200, cuerpo=None):
        def falso(url, datos, region):
            self.envios.append((url, json.loads(datos), region))
            return estado, cuerpo if cuerpo is not None else json.dumps({"access_token": TOKEN, "expires_in": 900}).encode()
        return falso

    def test_pide_el_token_firmado_al_endpoint_de_la_region(self):
        datos = connection.parametros_amplify(enviar=self.enviar())
        self.assertEqual(self.envios, [("https://eu-north-1.oauth.signin.aws/v1/token",
                                        {"grant_type": "client_credentials", "resource": "amplifygen3.amazonaws.com"},
                                        "eu-north-1")])
        self.assertEqual((datos["host"], datos["port"], datos["user"], datos["database"], datos["password"]),
                         ("rele-ficticio.db.amplify.app", 5432, "amplify_admin", "amplify", TOKEN))
        self.assertTrue(datos["ssl_context"].check_hostname)
        self.assertEqual(datos["ssl_context"].verify_mode, ssl.CERT_REQUIRED)

    def test_reutiliza_el_token_hasta_poco_antes_de_caducar(self):
        reloj = [0.0]
        for t in (0.0, 100.0, 599.0):
            reloj[0] = t
            connection.parametros_amplify(enviar=self.enviar(), reloj=lambda: reloj[0])
        self.assertEqual(len(self.envios), 1)
        reloj[0] = 601.0  # 900 s de validez menos 300 de margen
        connection.parametros_amplify(enviar=self.enviar(), reloj=lambda: reloj[0])
        self.assertEqual(len(self.envios), 2)

    def test_no_usa_la_cli_aunque_haya_destino_de_la_cli(self):
        with mock.patch.dict(os.environ, {"GARMIN_AMPLIFY_APP": "otra", "GARMIN_AMPLIFY_ENV": "otro"}):
            connection.parametros_amplify(enviar=self.enviar())
        self.assertEqual(len(self.envios), 1)

    def test_rechaza_hosts_que_no_son_de_amplify(self):
        for host in ("evil.example.com", "x.db.amplify.app.evil.com", "127.0.0.1", "x.backend.amplify.app"):
            with self.subTest(host=host), mock.patch.dict(os.environ, {"AMPLIFY_DATABASE_HOST": host}):
                with self.assertRaises(PlanError):
                    connection.parametros_amplify(enviar=self.enviar())
        self.assertEqual(self.envios, [])

    def test_rechaza_rama_o_rele_mal_configurados(self):
        for cambio in ({"AMPLIFY_BACKEND_BRANCH_ARN": ""}, {"AMPLIFY_BACKEND_BRANCH_ARN": "arn:aws:iam::1:role/x"},
                       {"AMPLIFY_DATABASE_PORT": "0"}, {"AMPLIFY_DATABASE_PORT": "x"},
                       {"AMPLIFY_DATABASE_NAME": "a;b"}):
            with self.subTest(cambio=cambio), mock.patch.dict(os.environ, cambio):
                with self.assertRaises(PlanError):
                    connection.parametros_amplify(enviar=self.enviar())
        self.assertEqual(self.envios, [])

    def test_errores_sin_token_ni_detalle_del_servicio(self):
        casos = [self.enviar(403, f"denegado {TOKEN} 000000000000".encode()), self.enviar(200, b"no json"),
                 self.enviar(200, json.dumps({"access_token": "", "expires_in": 900}).encode()),
                 self.enviar(200, json.dumps({"access_token": TOKEN, "expires_in": 0}).encode())]
        def roto(*_):
            raise OSError(f"fallo con {TOKEN}")
        for enviar in (*casos, roto):
            connection._token.update(clave=None, datos=None, hasta=0.0)
            with self.assertRaises(PlanError) as e:
                connection.parametros_amplify(enviar=enviar)
            self.assertNotIn(TOKEN, str(e.exception))
            self.assertNotIn("000000000000", str(e.exception))


if __name__ == "__main__":
    unittest.main()
