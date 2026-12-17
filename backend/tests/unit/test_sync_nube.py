"""Sincronizar en producción (spec 0103, D5, T056–T059). Sin Garmin real, sin base y sin red: todo con dobles."""
import base64
import json
import logging
import os
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock


from app.domain.errors import Conflicto, ErrorSincronizacion
from app.services import sync_nube, sync_service

EMAIL, CLAVE = "prueba@ejemplo.invalid", "clave-de-prueba-que-no-debe-salir"
AHORA = datetime(2026, 12, 16, 12, 0, tzinfo=timezone.utc)


class BDFalsa:
    def __init__(self, candado=True, freno=None):
        self.usuario, self.candado, self.freno, self.cerrada, self.metricas = 1, candado, freno, False, {}

    def candado_sync(self):
        return self.candado

    def run(self, sql, **_):
        return [[self.freno]] if "metricas" in sql else []

    def guardar_metrica(self, nombre, datos):
        self.metricas[nombre] = datos

    def cerrar(self):
        self.cerrada = True


class ErrorAuth(Exception):
    pass


class ErrorLimite(Exception):
    pass


def sincronizador(bd, conectar):
    return sync_nube.SincronizadorNube(base=lambda: bd, conectar=conectar, ahora=lambda: AHORA)


class SincronizadorNubeTest(unittest.TestCase):
    def setUp(self):
        self.marca = sync_nube.CREDENCIALES.set((EMAIL, CLAVE))
        self.addCleanup(sync_nube.CREDENCIALES.reset, self.marca)
        modulo = mock.MagicMock(GarminConnectAuthenticationError=ErrorAuth,
                                GarminConnectTooManyRequestsError=ErrorLimite)
        parche = mock.patch.dict("sys.modules", {"garminconnect": modulo})
        parche.start()
        self.addCleanup(parche.stop)

    def _ok(self, bd, conectar):
        with mock.patch.object(sync_service, "sincronizar", side_effect=lambda *_: print("Sync OK (7 días): 2 nuevas")) as s, \
                mock.patch.object(sync_service, "completar_detalles", return_value=0) as d:
            r = sincronizador(bd, conectar)()
        return r, s, d

    def test_sincroniza_con_la_politica_fija_y_suelta_el_candado(self):
        bd, usadas = BDFalsa(), []
        r, s, d = self._ok(bd, lambda e, c: (usadas.append((e, c)) or "api", False))
        self.assertEqual(r, {"estado": "ok", "resumen": "Sync OK (7 días): 2 nuevas"})
        self.assertEqual(usadas, [(EMAIL, CLAVE)])
        s.assert_called_once_with(bd, "api")  # sin fechas ni borrar
        self.assertTrue(bd.cerrada)

    def test_sin_credenciales_no_llama_a_garmin(self):
        sync_nube.CREDENCIALES.set(None)
        llamado = mock.Mock()
        with self.assertRaisesRegex(ErrorSincronizacion, "Faltan las credenciales"):
            sincronizador(BDFalsa(), llamado)()
        llamado.assert_not_called()

    def test_candado_cogido_da_conflicto(self):
        llamado = mock.Mock()
        with self.assertRaises(Conflicto):
            sincronizador(BDFalsa(candado=False), llamado)()
        llamado.assert_not_called()

    def test_verificacion_frena_sin_reintentar(self):
        bd, llamado = BDFalsa(), mock.Mock(return_value=("api", True))
        with self.assertRaisesRegex(ErrorSincronizacion, "verificación"):
            sincronizador(bd, llamado)()
        self.assertEqual(llamado.call_count, 1)
        hasta = datetime.fromisoformat(bd.metricas[sync_nube.MARCA_FRENO]["hasta"])
        self.assertEqual(hasta, AHORA + sync_nube.FRENO)

    def test_usuario_o_limite_frenan_con_mensaje_fijo(self):
        for error, texto in ((ErrorAuth(f"bad login for {EMAIL}"), "usuario o la contraseña"),
                             (ErrorLimite("429"), "limitado")):
            bd = BDFalsa()
            with self.subTest(texto), self.assertRaises(ErrorSincronizacion) as e:
                sincronizador(bd, mock.Mock(side_effect=error))()
            self.assertIn(texto, str(e.exception))
            self.assertNotIn(EMAIL, str(e.exception))
            self.assertIn(sync_nube.MARCA_FRENO, bd.metricas)

    def test_con_freno_vigente_no_intenta_el_login(self):
        llamado = mock.Mock()
        bd = BDFalsa(freno=(AHORA + timedelta(minutes=5)).isoformat())
        with self.assertRaisesRegex(ErrorSincronizacion, "30 minutos"):
            sincronizador(bd, llamado)()
        llamado.assert_not_called()

    def test_freno_caducado_deja_sincronizar(self):
        bd = BDFalsa(freno=(AHORA - timedelta(minutes=1)).isoformat())
        r, _, _ = self._ok(bd, lambda e, c: ("api", False))
        self.assertEqual(r["estado"], "ok")

    def test_un_fallo_raro_no_ensena_su_texto(self):
        with self.assertLogs("sync", logging.WARNING) as registros, self.assertRaises(ErrorSincronizacion) as e, \
                mock.patch.object(sync_service, "sincronizar", side_effect=RuntimeError(CLAVE)):
            sincronizador(BDFalsa(), lambda e, c: ("api", False))()
        self.assertNotIn(CLAVE, str(e.exception) + "".join(registros.output))


class EventoLambdaTest(unittest.TestCase):
    """Las credenciales del evento solo valen en POST /sync, no llegan a FastAPI ni a las respuestas o registros."""

    @classmethod
    def setUpClass(cls):
        entorno = {"GARMIN_API_MODO": "lambda", "GARMIN_API_ORIGEN": "https://panel.ejemplo.invalid"}
        cls.parche = mock.patch.dict(os.environ, entorno)
        cls.parche.start()
        from app import lambda_handler
        from app.main import crear_app
        cls.lh = lambda_handler
        cls.vistas = []

        def sincronizar():
            cls.vistas.append(sync_nube.CREDENCIALES.get())
            return {"estado": "ok", "resumen": "Sync OK"}
        cls.app = crear_app(dashboard=lambda: {}, sincronizar=sincronizar)

    @classmethod
    def tearDownClass(cls):
        cls.parche.stop()

    def evento(self, ruta="/api/v1/sync", metodo="POST", garmin=None):
        e = {"method": metodo, "path": ruta, "query": "",
             "headers": {"x-notas": "1", "origin": "https://panel.ejemplo.invalid", "content-type": "application/json"},
             "body": base64.b64encode(b"{}").decode(), "version": 2,
             "identidad": {"user_id": 1, "rol": "propietario"}, "origen": "web", "request_id": "0123456789abcdef"}
        if garmin is not None:
            e["credenciales_garmin"] = garmin
        return e

    def test_las_credenciales_llegan_solo_a_la_sincronizacion(self):
        self.vistas.clear()
        registros = []
        manejador = logging.Handler(logging.DEBUG)
        manejador.emit = lambda reg: registros.append(reg.getMessage())
        raiz = logging.getLogger()
        raiz.addHandler(manejador)
        try:
            r = self.lh.atender(self.app, self.evento(garmin={"email": EMAIL, "clave": CLAVE}), comprobar=lambda i: None)
        finally:
            raiz.removeHandler(manejador)
        self.assertFalse([m for m in registros if CLAVE in m or EMAIL in m])
        self.assertEqual(r["statusCode"], 200, base64.b64decode(r["body"]))
        self.assertEqual(self.vistas, [(EMAIL, CLAVE)])
        self.assertNotIn(CLAVE, json.dumps(r))
        self.assertIsNone(sync_nube.CREDENCIALES.get())

    def test_en_otra_ruta_o_mal_formadas_se_rechazan(self):
        for evento in (self.evento("/api/v1/notas", garmin={"email": EMAIL, "clave": CLAVE}),
                       self.evento("/api/v1/sync", "GET", garmin={"email": EMAIL, "clave": CLAVE}),
                       self.evento(garmin={"email": EMAIL}), self.evento(garmin="texto"),
                       self.evento(garmin={"email": EMAIL, "clave": "x" * 300})):
            with self.subTest(evento.get("path")):
                # 400 si el evento está mal; 403 si la ruta ni siquiera está en la lista positiva (spec 0106)
                self.assertIn(self.lh.atender(self.app, evento, comprobar=lambda i: None)["statusCode"], (400, 403))

    def test_sincronizar_ya_no_es_solo_del_pc(self):
        from app.config import settings as s
        self.assertFalse(s.solo_desde_el_pc("POST", "/api/v1/sync"))
        self.assertTrue(s.solo_desde_el_pc("POST", "/api/v1/plan-garmin/sincronizacion"))


class PublicarNubeTest(unittest.TestCase):
    """D7: publicar usa la misma sesión; si no se abre, SinSesion y no se crea nada."""

    def setUp(self):
        modulo = mock.MagicMock(GarminConnectAuthenticationError=ErrorAuth,
                                GarminConnectTooManyRequestsError=ErrorLimite)
        parche = mock.patch.dict("sys.modules", {"garminconnect": modulo})
        parche.start()
        self.addCleanup(parche.stop)

    def test_conecta_con_las_credenciales_de_la_peticion(self):
        from app.integrations import garmin_client, garmin_entrenamientos as g
        marca = sync_nube.CREDENCIALES.set((EMAIL, CLAVE))
        self.addCleanup(sync_nube.CREDENCIALES.reset, marca)
        with mock.patch.object(garmin_client, "conectar_con_clave", return_value=("api", False)) as c:
            self.assertEqual(g.GarminNube().conectar(), "api")
        c.assert_called_once_with(EMAIL, CLAVE)

    def test_sin_credenciales_o_con_verificacion_no_hay_sesion(self):
        from app.integrations import garmin_client, garmin_entrenamientos as g
        for credenciales, respuesta in ((None, ("api", False)), ((EMAIL, CLAVE), ("api", True))):
            marca = sync_nube.CREDENCIALES.set(credenciales)
            try:
                with self.subTest(credenciales is None), \
                        mock.patch.object(garmin_client, "conectar_con_clave", return_value=respuesta), \
                        self.assertRaises(g.SinSesion):
                    g.GarminNube().conectar()
            finally:
                sync_nube.CREDENCIALES.reset(marca)

    def test_las_credenciales_valen_al_publicar_y_no_en_otras_rutas(self):
        from app.config import settings as s
        self.assertTrue(s.con_credenciales_garmin("POST", "/api/v1/entrenamientos-pdf/publicaciones"))
        self.assertTrue(s.con_credenciales_garmin("POST", "/api/v1/entrenamientos-pdf/publicaciones/x/programar"))
        self.assertFalse(s.con_credenciales_garmin("GET", "/api/v1/entrenamientos-pdf/publicaciones"))
        self.assertFalse(s.con_credenciales_garmin("POST", "/api/v1/plan-garmin/sincronizacion"))


if __name__ == "__main__":
    unittest.main()
