"""Spec 0103, D2 (T047 y T048): la misma API dentro de Lambda. Sin red, sin AWS, sin base y sin datos reales."""
import base64
import gzip
import json
import os
import unittest
from unittest import mock

from app import lambda_handler as lh
from app.config import settings as s
from app.main import crear_app
from tests.contract.test_dashboard import Memoria, fixture_dashboard, llamar

ORIGEN = "https://garmin-claude.amplify.app"
LAMBDA = {s.MODO_API: "lambda", s.ORIGEN_API: ORIGEN}


class Prohibido:
    """Garmin, Ollama y los subprocesos: en Lambda no se deben tocar."""

    def __getattr__(self, nombre):
        raise AssertionError(f"se ha llamado a {nombre} en Lambda")


PROPIETARIO = {"user_id": 1, "rol": "propietario"}
USUARIO_A = {"user_id": 2, "rol": "usuario"}


def evento(metodo, ruta, cuerpo=None, consulta="", identidad=PROPIETARIO, origen="web", **cabeceras):
    base = {"x-notas": "1", "content-type": "application/json"}
    base.update({k.replace("_", "-"): v for k, v in cabeceras.items()})
    datos = None if cuerpo is None else base64.b64encode(json.dumps(cuerpo).encode()).decode()
    return {"method": metodo, "path": ruta, "query": consulta, "headers": base, "body": datos,
            "version": 2, "identidad": dict(identidad), "origen": origen, "request_id": "0123456789abcdef"}


def sin_base(identidad):
    """Doble de la comprobación de la cuenta en la base: todas activas con el rol que dicen."""


def contenido(respuesta):
    datos = base64.b64decode(respuesta["body"])
    if respuesta["headers"].get("content-encoding") == "gzip":
        datos = gzip.decompress(datos)
    return json.loads(datos)


class ModoTest(unittest.TestCase):
    def test_por_defecto_local_y_sin_cambios(self):
        self.assertEqual(s.modo_api({}), "local")
        self.assertEqual(s.permitidos({}), (s.HOSTS_PERMITIDOS, s.ORIGENES_PERMITIDOS))

    def test_modo_desconocido_se_rechaza(self):
        with self.assertRaises(ValueError):
            s.modo_api({s.MODO_API: "nube"})

    def test_lambda_solo_con_host_fijo_y_origen_https(self):
        self.assertEqual(s.permitidos(LAMBDA), (frozenset({s.HOST_LAMBDA}), frozenset({ORIGEN})))
        for malo in ("", "http://garmin-claude.amplify.app", "https://garmin-claude.amplify.app/", "https://x.app:8443",
                     "https://*.amplify.app", "https://garmin-claude.amplify.app/ruta", "https://localhost"):
            with self.subTest(origen=malo), self.assertRaises(ValueError):
                s.permitidos({s.MODO_API: "lambda", s.ORIGEN_API: malo})

    def test_que_operaciones_son_solo_del_pc(self):
        for metodo, ruta in (("POST", "/api/v1/plan-garmin/sincronizacion"),):
            self.assertTrue(s.solo_desde_el_pc(metodo, ruta), ruta)
        for metodo, ruta in (("GET", "/api/v1/entrenamientos-pdf/publicaciones"), ("GET", "/api/v1/vistas"),
                             ("POST", "/api/v1/notas"), ("GET", "/api/v1/synchro"),
                             ("POST", "/api/v1/sync"), ("POST", s.RUTA_PDF),  # en la nube con D5, D6 y D7
                             ("POST", "/api/v1/entrenamientos-pdf/publicaciones"),
                             ("POST", "/api/v1/entrenamientos-pdf/publicaciones/x/programar")):
            self.assertFalse(s.solo_desde_el_pc(metodo, ruta), ruta)


class LambdaTest(unittest.TestCase):
    def setUp(self):
        entorno = mock.patch.dict(os.environ, LAMBDA)
        entorno.start()
        self.addCleanup(entorno.stop)
        self.notas = Memoria(["fecha", "texto"])
        self.app = crear_app(dashboard=fixture_dashboard, notas=self.notas, comidas=Memoria(["fecha", "momento", "texto"]),
                             sincronizar=Prohibido(), importador=Prohibido(), publicador=Prohibido(),
                             plan_garmin=Prohibido())

    def atender(self, *args, **kwargs):
        return lh.atender(self.app, evento(*args, **kwargs), comprobar=sin_base)

    def test_lee_y_escribe_como_en_local(self):
        r = self.atender("POST", "/api/v1/notas", {"fecha": "2026-12-01", "texto": "sintética"}, origin=ORIGEN)
        self.assertEqual(r["statusCode"], 200, contenido(r))
        r = self.atender("GET", "/api/v1/notas")
        self.assertEqual([n["texto"] for n in contenido(r)["items"]], ["sintética"])

    def test_sin_cabecera_o_con_otro_origen_no_entra(self):
        sin = evento("GET", "/api/v1/notas")
        del sin["headers"]["x-notas"]
        self.assertEqual(lh.atender(self.app, sin, comprobar=sin_base)["statusCode"], 403)
        for origen in ("http://127.0.0.1:5180", "https://evil.example.com"):
            r = self.atender("POST", "/api/v1/notas", {"fecha": "2026-12-01", "texto": "x"}, origin=origen)
            self.assertEqual(r["statusCode"], 403, origen)
        self.assertEqual(self.notas.filas, {})

    def test_un_host_de_loopback_no_vale_en_lambda(self):
        estado, _, _ = llamar(self.app, "GET", "/api/v1/notas")
        self.assertEqual(estado, 403)

    def test_el_plan_en_garmin_responde_solo_desde_el_pc(self):
        # Spec 0106: en la nube ya no llega a la API; la lista positiva lo deniega a todos antes
        for metodo, ruta in (("POST", "/api/v1/plan-garmin/sincronizacion"),):
            r = self.atender(metodo, ruta, {}, origin=ORIGEN)
            self.assertEqual(r["statusCode"], 403, ruta)
            self.assertEqual(contenido(r)["code"], "prohibido")

    def test_el_dashboard_va_comprimido_y_es_el_mismo(self):
        # El dashboard sintético es pequeño: se baja el umbral para que se comprima como el real (unos 4 MB)
        with mock.patch.object(lh, "COMPRIMIR_DESDE", 0):
            r = self.atender("GET", "/api/v1/dashboard")
        self.assertEqual(r["statusCode"], 200)
        self.assertEqual(r["headers"]["content-encoding"], "gzip")
        with mock.patch.dict(os.environ, {s.MODO_API: "local"}):
            local = crear_app(dashboard=fixture_dashboard)
            _, _, esperado = llamar(local, "GET", "/api/v1/dashboard")
        self.assertEqual(contenido(r), esperado)

    def test_solo_pasan_las_cabeceras_de_la_lista(self):
        _, _, _, cabeceras, _ = lh.leer_evento(evento("GET", "/api/v1/notas", cookie="__Host-garmin=secreto",
                                                      authorization="Bearer x", host="127.0.0.1", x_user="2"))
        self.assertEqual(set(cabeceras), {"x-notas", "content-type"})

    def test_eventos_raros_dan_400_sin_llamar_a_la_api(self):
        malos = [None, [], {"method": "GET"}, evento("GET", "/otra"), evento("TRACE", "/api/v1/notas"),
                 evento("GET", "/api/v1/notas?x=1"), {**evento("POST", "/api/v1/notas"), "body": "no-es-base64!"},
                 {**evento("GET", "/api/v1/notas"), "headers": {"x-notas": 1}},
                 {**evento("POST", "/api/v1/notas"), "body": "A" * (s.MAXIMO_CUERPO_BYTES * 2)}]
        for malo in malos:
            with self.subTest(evento=str(malo)[:60]):
                r = lh.atender(self.app, malo, comprobar=sin_base)
                self.assertEqual(r["statusCode"], 400)
                self.assertEqual(contenido(r)["code"], "peticion")

    def test_respuesta_demasiado_grande_se_corta(self):
        with mock.patch.object(lh, "MAXIMO_RESPUESTA", 10):
            r = self.atender("GET", "/api/v1/dashboard")
        self.assertEqual(r["statusCode"], 503)


class ContratoV2Test(unittest.TestCase):
    """Spec 0106, T017 y T036: identidad del evento privado, lista positiva, secretos y limpieza del contexto."""

    def setUp(self):
        entorno = mock.patch.dict(os.environ, LAMBDA)
        entorno.start()
        self.addCleanup(entorno.stop)
        self.vistos = []
        self.notas = Memoria(["fecha", "texto"])
        self.app = crear_app(dashboard=fixture_dashboard, notas=self.notas, comidas=Memoria(["fecha", "momento", "texto"]),
                             sincronizar=Prohibido(), importador=Prohibido(), publicador=Prohibido(),
                             plan_garmin=Prohibido())

    def comprobar(self, identidad):
        from app.domain.identidad import identidad_peticion
        self.vistos.append((identidad, identidad_peticion()))

    def test_sin_identidad_o_con_contrato_viejo_se_deniega_sin_llamar(self):
        base = evento("GET", "/api/v1/notas")
        malos = {
            "v1": {k: v for k, v in base.items() if k not in ("version", "identidad", "origen", "request_id")},
            "sin identidad": {**base, "identidad": None},
            "usuario 0": {**base, "identidad": {"user_id": 0, "rol": "usuario"}},
            "usuario texto": {**base, "identidad": {"user_id": "1", "rol": "propietario"}},
            "usuario bool": {**base, "identidad": {"user_id": True, "rol": "propietario"}},
            "rol inventado": {**base, "identidad": {"user_id": 2, "rol": "admin"}},
            "campos de más": {**base, "identidad": {"user_id": 2, "rol": "usuario", "estado": "activo"}},
            "origen raro": {**base, "origen": "cli"},
            "sin request_id": {**base, "request_id": None},
            "versión 3": {**base, "version": 3},
        }
        for nombre, malo in malos.items():
            with self.subTest(nombre):
                r = lh.atender(self.app, malo, comprobar=self.comprobar)
                self.assertEqual(r["statusCode"], 403)
        self.assertEqual(self.vistos, [])

    def test_lista_positiva_por_rol(self):
        casos = [("POST", "/api/v1/sync", USUARIO_A), ("POST", s.RUTA_PDF, USUARIO_A),
                 ("GET", "/api/v1/entrenamientos-pdf/publicaciones", USUARIO_A), ("POST", "/api/v1/recalculo", USUARIO_A),
                 ("POST", "/api/v1/plan-garmin/sincronizacion", PROPIETARIO), ("GET", "/api/v1/no-existe", PROPIETARIO),
                 ("GET", "/api/v1/notas/", PROPIETARIO), ("GET", "/api/v1/../v1/notas", PROPIETARIO),
                 ("GET", "/api/v1/vistas/actividad/1%2F2", PROPIETARIO), ("GET", "/api/v1//notas", PROPIETARIO),
                 ("GET", "/api/v1/docs", PROPIETARIO), ("GET", "/api/v1/openapi.json", USUARIO_A)]
        for metodo, ruta, quien in casos:
            with self.subTest(ruta=ruta, rol=quien["rol"]):
                r = lh.atender(self.app, evento(metodo, ruta, {}, identidad=quien, origin=ORIGEN), comprobar=self.comprobar)
                self.assertEqual(r["statusCode"], 403)
                self.assertEqual(contenido(r)["code"], "prohibido")
        self.assertEqual(self.vistos, [])

    def test_mcp_solo_lectura_del_propietario(self):
        for metodo, ruta, quien, esperado in (("GET", "/api/v1/notas", PROPIETARIO, 200),
                                              ("GET", "/api/v1/notas", USUARIO_A, 403),
                                              ("POST", "/api/v1/notas", PROPIETARIO, 403),
                                              ("GET", "/api/v1/dashboard", PROPIETARIO, 403)):
            with self.subTest(metodo=metodo, ruta=ruta, rol=quien["rol"]):
                ev = evento(metodo, ruta, {"fecha": "2026-12-01", "texto": "x"} if metodo == "POST" else None,
                            identidad=quien, origen="mcp", origin=ORIGEN)
                self.assertEqual(lh.atender(self.app, ev, comprobar=self.comprobar)["statusCode"], esperado)
        self.assertEqual(self.notas.filas, {})

    def test_secretos_solo_con_la_cuenta_propietaria(self):
        ev = {**evento("POST", "/api/v1/sync", {}, identidad=USUARIO_A, origin=ORIGEN),
              "credenciales_garmin": {"email": "x@example.invalid", "clave": "inventada"}}
        self.assertEqual(lh.atender(self.app, ev, comprobar=self.comprobar)["statusCode"], 403)  # ruta denegada antes
        ev = {**evento("POST", "/api/v1/notas", {"fecha": "2026-12-01", "texto": "x"}, identidad=USUARIO_A, origin=ORIGEN),
              "credenciales_garmin": {"email": "x@example.invalid", "clave": "inventada"}}
        self.assertEqual(lh.atender(self.app, ev, comprobar=self.comprobar)["statusCode"], 400)
        ev = {**evento("POST", "/api/v1/notas", {"fecha": "2026-12-01", "texto": "x"}, identidad=USUARIO_A, origin=ORIGEN),
              "clave_ia": "inventada"}
        self.assertEqual(lh.atender(self.app, ev, comprobar=self.comprobar)["statusCode"], 400)
        self.assertEqual((self.notas.filas, self.vistos), ({}, []))

    def test_la_funcion_publica_solo_atiende_cuentas_ordinarias_de_la_web(self):
        with mock.patch.dict(os.environ, {"GARMIN_API_PUBLICO": "1"}):
            self.assertEqual(lh.atender(self.app, evento("GET", "/api/v1/notas"), comprobar=self.comprobar)["statusCode"], 403)
            ev = evento("GET", "/api/v1/notas", identidad=PROPIETARIO, origen="mcp")
            self.assertEqual(lh.atender(self.app, ev, comprobar=self.comprobar)["statusCode"], 403)
            ev = evento("GET", "/api/v1/notas", identidad=USUARIO_A)
            self.assertEqual(lh.atender(self.app, ev, comprobar=self.comprobar)["statusCode"], 200)

    def test_la_cuenta_se_comprueba_en_la_base_y_el_contexto_se_limpia(self):
        from app.domain.identidad import identidad_peticion
        r = lh.atender(self.app, evento("GET", "/api/v1/notas", identidad=USUARIO_A), comprobar=self.comprobar)
        self.assertEqual(r["statusCode"], 200)
        (identidad, en_peticion), = self.vistos
        self.assertEqual((identidad.user_id, identidad.rol, en_peticion), (2, "usuario", identidad))
        self.assertIsNone(identidad_peticion())

        def suspendida(_):
            raise RuntimeError("cuenta suspendida")
        r = lh.atender(self.app, evento("POST", "/api/v1/notas", {"fecha": "2026-12-01", "texto": "x"},
                                        identidad=USUARIO_A, origin=ORIGEN), comprobar=suspendida)
        self.assertEqual(r["statusCode"], 403)
        self.assertEqual(self.notas.filas, {})
        self.assertIsNone(identidad_peticion())


class HandlerTest(unittest.TestCase):
    def test_sin_modo_lambda_no_arranca(self):
        with mock.patch.dict(os.environ, {s.MODO_API: "local"}), mock.patch.object(lh, "_app", None):
            with self.assertRaises(RuntimeError):
                lh.handler(evento("GET", "/api/v1/health"), None)


if __name__ == "__main__":
    unittest.main()
