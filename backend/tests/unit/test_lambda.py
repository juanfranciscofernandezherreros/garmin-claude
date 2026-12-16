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


def evento(metodo, ruta, cuerpo=None, consulta="", **cabeceras):
    base = {"x-notas": "1", "content-type": "application/json"}
    base.update({k.replace("_", "-"): v for k, v in cabeceras.items()})
    datos = None if cuerpo is None else base64.b64encode(json.dumps(cuerpo).encode()).decode()
    return {"method": metodo, "path": ruta, "query": consulta, "headers": base, "body": datos}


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
        for metodo, ruta in (("POST", "/api/v1/plan-garmin/sincronizacion"), ("POST", s.RUTA_PDF), ("POST", "/api/v1/entrenamientos-pdf/publicaciones"),
                             ("POST", "/api/v1/entrenamientos-pdf/publicaciones/x/programar")):
            self.assertTrue(s.solo_desde_el_pc(metodo, ruta), ruta)
        for metodo, ruta in (("GET", "/api/v1/entrenamientos-pdf/publicaciones"), ("GET", "/api/v1/vistas"),
                             ("POST", "/api/v1/notas"), ("GET", "/api/v1/synchro"),
                             ("POST", "/api/v1/sync")):  # sincronizar en la nube con D5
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
        return lh.atender(self.app, evento(*args, **kwargs))

    def test_lee_y_escribe_como_en_local(self):
        r = self.atender("POST", "/api/v1/notas", {"fecha": "2026-12-01", "texto": "sintética"}, origin=ORIGEN)
        self.assertEqual(r["statusCode"], 200, contenido(r))
        r = self.atender("GET", "/api/v1/notas")
        self.assertEqual([n["texto"] for n in contenido(r)["items"]], ["sintética"])

    def test_sin_cabecera_o_con_otro_origen_no_entra(self):
        sin = evento("GET", "/api/v1/notas")
        del sin["headers"]["x-notas"]
        self.assertEqual(lh.atender(self.app, sin)["statusCode"], 403)
        for origen in ("http://127.0.0.1:5180", "https://evil.example.com"):
            r = self.atender("POST", "/api/v1/notas", {"fecha": "2026-12-01", "texto": "x"}, origin=origen)
            self.assertEqual(r["statusCode"], 403, origen)
        self.assertEqual(self.notas.filas, {})

    def test_un_host_de_loopback_no_vale_en_lambda(self):
        estado, _, _ = llamar(self.app, "GET", "/api/v1/notas")
        self.assertEqual(estado, 403)

    def test_escribir_en_garmin_y_ollama_responden_solo_desde_el_pc(self):
        for metodo, ruta in (("POST", "/api/v1/plan-garmin/sincronizacion"),
                             ("POST", "/api/v1/entrenamientos-pdf/publicaciones")):
            r = self.atender(metodo, ruta, {}, origin=ORIGEN)
            self.assertEqual(r["statusCode"], 503, ruta)
            self.assertEqual(contenido(r)["code"], "sin_sincronizar")
            self.assertEqual(contenido(r)["message"], "Solo desde el PC.")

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
                r = lh.atender(self.app, malo)
                self.assertEqual(r["statusCode"], 400)
                self.assertEqual(contenido(r)["code"], "peticion")

    def test_respuesta_demasiado_grande_se_corta(self):
        with mock.patch.object(lh, "MAXIMO_RESPUESTA", 10):
            r = self.atender("GET", "/api/v1/dashboard")
        self.assertEqual(r["statusCode"], 503)


class HandlerTest(unittest.TestCase):
    def test_sin_modo_lambda_no_arranca(self):
        with mock.patch.dict(os.environ, {s.MODO_API: "local"}), mock.patch.object(lh, "_app", None):
            with self.assertRaises(RuntimeError):
                lh.handler(evento("GET", "/api/v1/health"), None)


if __name__ == "__main__":
    unittest.main()
