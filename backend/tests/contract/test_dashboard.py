"""T022: contrato de dashboard, health, notas y comidas. Sin red, sin base y sin datos reales.

Llama a la aplicación ASGI directamente: no hace falta ningún cliente HTTP añadido.
"""
import asyncio
import json
import unittest
from datetime import date, datetime, timezone
from pathlib import Path

from app.domain.errors import ErrorDashboard, ErrorLectura
from app.main import crear_app
from app.schemas.dashboard import DashboardResponse

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
SECRETO = "postgresql://usuario:secreto@servidor/base"


def fixture_dashboard():
    d = json.loads((FIXTURES / "dashboard.json").read_text(encoding="utf-8"))
    return DashboardResponse(**{k: v for k, v in d.items() if not k.startswith("_")})


class Memoria:
    """Repositorio en memoria para notas (crear(fecha, texto)) y comidas (crear(fecha, momento, texto))."""

    def __init__(self, campos):
        self.campos, self.filas, self.siguiente = campos, {}, 1

    def listar(self):
        return list(self.filas.values())

    def crear(self, *valores):
        fila = {"id": self.siguiente, **dict(zip(self.campos, valores))}
        self.filas[self.siguiente] = fila
        self.siguiente += 1
        return [fila]

    def cambiar(self, ident, *valores):
        if ident not in self.filas:
            return []
        self.filas[ident].update(zip(self.campos[1:], valores))
        return [self.filas[ident]]

    def borrar(self, ident):
        fila = self.filas.pop(ident, None)
        return [fila] if fila else []


class MemoriaPeso:
    """Pesajes a mano y báscula en memoria, con la misma forma que app.repositories.peso."""

    def __init__(self):
        self.pesos, self.basculas = {}, {}

    def listar(self):
        return [{"fecha": f, "origen": "manual", "kg": kg} for f, kg in sorted(self.pesos.items())]

    def poner(self, fecha, kg):
        self.pesos[fecha] = kg

    def quitar(self, fecha):
        return self.pesos.pop(fecha, None) is not None

    def listar_bascula(self):
        return [{"fecha": f, **v} for f, v in sorted(self.basculas.items())]

    def poner_bascula(self, fecha, valores):
        self.basculas.setdefault(fecha, {}).update(valores)
        if "peso" in valores:
            self.pesos[fecha] = valores["peso"]

    def quitar_bascula(self, fecha):
        return self.basculas.pop(fecha, None) is not None


def llamar(app, metodo, ruta, cuerpo=None, **cabeceras):
    """(estado, cabeceras, JSON). Por defecto, una petición local válida."""
    base = {"host": "127.0.0.1:5182", "x-notas": "1", "content-type": "application/json"}
    for k, v in cabeceras.items():
        base[k.replace("_", "-")] = v
    datos = cuerpo if isinstance(cuerpo, bytes) else b"" if cuerpo is None else json.dumps(cuerpo).encode()
    base["content-length"] = str(len(datos))
    ruta, _, consulta = ruta.partition("?")
    scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": metodo, "scheme": "http",
             "path": ruta, "raw_path": ruta.encode(), "query_string": consulta.encode(), "root_path": "",
             "headers": [(k.encode(), v.encode()) for k, v in base.items() if v is not None],
             "client": ("127.0.0.1", 50000), "server": ("127.0.0.1", 5182)}
    mensajes, enviado = [], False

    async def recibir():
        nonlocal enviado
        if not enviado:
            enviado = True
            return {"type": "http.request", "body": datos, "more_body": False}
        await asyncio.sleep(3600)

    async def enviar(m):
        mensajes.append(m)

    asyncio.run(app(scope, recibir, enviar))
    inicio = next(m for m in mensajes if m["type"] == "http.response.start")
    contenido = b"".join(m.get("body", b"") for m in mensajes if m["type"] == "http.response.body")
    try:
        contenido = json.loads(contenido)
    except ValueError:
        pass
    return inicio["status"], {k.decode(): v.decode() for k, v in inicio["headers"]}, contenido


class Base(unittest.TestCase):
    def setUp(self):
        self.notas = Memoria(["fecha", "texto"])
        self.comidas = Memoria(["fecha", "momento", "texto"])
        self.app = crear_app(dashboard=fixture_dashboard, notas=self.notas, comidas=self.comidas)

    def pedir(self, metodo, ruta, cuerpo=None, **cabeceras):
        return llamar(self.app, metodo, ruta, cuerpo, **cabeceras)

    def error(self, respuesta, estado):
        self.assertEqual(respuesta[0], estado, respuesta[2])
        self.assertEqual(set(respuesta[2]), {"code", "message", "request_id", "field_errors"})


class LecturaTest(Base):
    def test_health(self):
        estado, _, cuerpo = self.pedir("GET", "/api/v1/health")
        self.assertEqual((estado, cuerpo), (200, {"status": "ok", "api_version": "v1"}))

    def test_dashboard_igual_que_el_fixture(self):
        estado, cabeceras, cuerpo = self.pedir("GET", "/api/v1/dashboard")
        self.assertEqual(estado, 200)
        self.assertEqual(cuerpo, json.loads(fixture_dashboard().model_dump_json()))
        self.assertEqual(cabeceras["cache-control"], "no-store")

    def test_dashboard_sin_datos_y_error_interno_sin_secretos(self):
        for excepcion, estado in ((ErrorDashboard("No hay actividades."), 503), (ErrorLectura("sin red"), 503),
                                  (RuntimeError(SECRETO), 500)):
            def roto(excepcion=excepcion):
                raise excepcion

            self.app.state.dashboard = roto
            with self.subTest(excepcion=type(excepcion).__name__):
                r = self.pedir("GET", "/api/v1/dashboard")
                self.error(r, estado)
                self.assertNotIn("secreto", json.dumps(r[2]))

    def test_openapi_y_sin_pagina_de_docs_externa(self):
        estado, _, cuerpo = self.pedir("GET", "/api/v1/openapi.json")
        self.assertEqual(estado, 200)
        self.assertEqual(set(cuerpo["paths"]), {"/api/v1/health", "/api/v1/dashboard", "/api/v1/estado", "/api/v1/notas",
                                                "/api/v1/notas/{nota_id}", "/api/v1/comidas",
                                                "/api/v1/comidas/{comida_id}", "/api/v1/plan", "/api/v1/sync",
                                                "/api/v1/vistas", "/api/v1/vistas/actividad/{actividad_id}", "/api/v1/comparacion", "/api/v1/peso",
                                                "/api/v1/peso/{fecha}", "/api/v1/bascula", "/api/v1/bascula/{fecha}",
                                                "/api/v1/plan/{seccion}/{clave}", "/api/v1/entrenamientos-pdf/interpretar",
                                                "/api/v1/entrenamientos-pdf/publicaciones",
                                                "/api/v1/entrenamientos-pdf/publicaciones/{idempotencyKey}/programar",
                                                "/api/v1/plan-garmin/estado",
                                                "/api/v1/plan-garmin/descarga",
                                                "/api/v1/plan-garmin/diferencias",
                                                "/api/v1/plan-garmin/comparacion",
                                                "/api/v1/plan-garmin/sincronizacion/preparar",
                                                "/api/v1/plan-garmin/sincronizacion/confirmar",
                                                "/api/v1/plan-garmin/operaciones",
                                                "/api/v1/plan-garmin/operaciones/{idOperacion}/resolver",
                                                "/api/v1/plan-garmin/operaciones/{idOperacion}/reintentar"})
        self.error(self.pedir("GET", "/docs"), 404)


class EstadoTest(Base):
    """P17 (spec 0096): /estado da lo que la cabecera y el pie necesitan, sin el cuerpo de /dashboard."""

    def setUp(self):
        super().setUp()
        self.app = crear_app(dashboard=fixture_dashboard, notas=self.notas, comidas=self.comidas, huella=lambda: "h")

    def test_mismos_datos_que_dashboard_sin_su_cuerpo(self):
        e_estado, _, estado = self.pedir("GET", "/api/v1/estado")
        e_dash, _, dash = self.pedir("GET", "/api/v1/dashboard")
        self.assertEqual((e_estado, e_dash), (200, 200))
        self.assertEqual(set(estado), {"version", "generated_at", "actividades", "sync", "capabilities"})
        self.assertEqual(estado["actividades"], len(dash["data"]))
        for k in ("version", "generated_at", "sync", "capabilities"):
            self.assertEqual(estado[k], dash[k])

    def test_misma_marca_y_304(self):
        _, cab, _ = self.pedir("GET", "/api/v1/estado")
        _, cab_dash, _ = self.pedir("GET", "/api/v1/dashboard")
        self.assertTrue(cab["etag"])
        self.assertEqual(cab["etag"], cab_dash["etag"])
        estado, cab2, cuerpo = self.pedir("GET", "/api/v1/estado", if_none_match=cab["etag"])
        self.assertEqual((estado, cab2["etag"]), (304, cab["etag"]))
        self.assertEqual(cuerpo, b"")

    def test_fresco_ignora_la_marca(self):
        _, cab, _ = self.pedir("GET", "/api/v1/estado")
        self.assertEqual(self.pedir("GET", "/api/v1/estado?fresco=true", if_none_match=cab["etag"])[0], 200)

    def test_exige_las_mismas_defensas(self):
        self.assertEqual(self.pedir("GET", "/api/v1/estado", x_notas=None)[0], 403)
        self.assertEqual(self.pedir("GET", "/api/v1/estado", host="otro.example")[0], 403)


class SeguridadTest(Base):
    def test_host_origen_y_cabecera(self):
        for cabeceras in ({"host": "otro.example"}, {"origin": "http://otro.example"}, {"x_notas": None}):
            for ruta in ("/api/v1/health", "/api/v1/notas"):
                with self.subTest(cabeceras=cabeceras, ruta=ruta):
                    self.error(self.pedir("GET", ruta, **cabeceras), 403)

    def test_cors_solo_para_el_frontend(self):
        _, cabeceras, _ = self.pedir("GET", "/api/v1/health", origin="http://127.0.0.1:5180")
        self.assertEqual(cabeceras["access-control-allow-origin"], "http://127.0.0.1:5180")
        estado, cabeceras, _ = self.pedir("OPTIONS", "/api/v1/notas", origin="http://127.0.0.1:5180",
                                          access_control_request_method="POST", access_control_request_headers="x-notas")
        self.assertEqual(estado, 200)
        self.assertEqual(cabeceras["access-control-allow-origin"], "http://127.0.0.1:5180")

    def test_cuerpo_demasiado_grande(self):
        self.error(self.pedir("POST", "/api/v1/notas", b"x" * 20001), 400)


class NotasTest(Base):
    def test_ciclo_completo(self):
        _, _, creada = self.pedir("POST", "/api/v1/notas", {"fecha": "2026-12-01", "texto": "  Prueba  "})
        self.assertEqual(creada, {"id": 1, "fecha": "2026-12-01", "texto": "Prueba"})
        self.assertEqual(self.pedir("GET", "/api/v1/notas")[2], {"items": [creada]})
        self.assertEqual(self.pedir("PATCH", "/api/v1/notas/1", {"texto": "Otra"})[2]["texto"], "Otra")
        self.assertEqual(self.pedir("DELETE", "/api/v1/notas/1")[0], 200)
        self.assertEqual(self.pedir("GET", "/api/v1/notas")[2], {"items": []})

    def test_errores(self):
        for cuerpo, estado in (({"fecha": "2026-12-01", "texto": " "}, 400), ({"fecha": "ayer", "texto": "a"}, 400),
                               ({"fecha": "2026-12-01", "texto": "a" * 2001}, 400),
                               ({"fecha": "2026-12-01", "texto": "a", "user_id": "9"}, 422),
                               ({"texto": "a"}, 422), (b"no es json", 422)):
            with self.subTest(cuerpo=str(cuerpo)[:60]):
                self.error(self.pedir("POST", "/api/v1/notas", cuerpo), estado)
        self.error(self.pedir("DELETE", "/api/v1/notas/99"), 404)
        self.error(self.pedir("PUT", "/api/v1/notas"), 405)
        self.assertEqual(self.notas.filas, {})


class ComidasTest(Base):
    def test_ciclo_y_reglas(self):
        nueva = {"fecha": date.today().isoformat(), "momento": 5, "texto": "Cena de prueba"}
        _, _, creada = self.pedir("POST", "/api/v1/comidas", nueva)
        self.assertEqual(creada, {"id": 1, **nueva})
        self.assertEqual(self.pedir("PATCH", "/api/v1/comidas/1", {"momento": 6, "texto": "Otra"})[2]["momento"], 6)
        for cambio, estado in (({"momento": 7}, 400), ({"fecha": "2999-01-01"}, 400), ({"momento": "5"}, 422)):
            with self.subTest(cambio=cambio):
                self.error(self.pedir("POST", "/api/v1/comidas", {**nueva, **cambio}), estado)
        self.assertEqual(self.pedir("DELETE", "/api/v1/comidas/1")[0], 200)
        self.error(self.pedir("PATCH", "/api/v1/comidas/1", {"momento": 1, "texto": "a"}), 404)


if __name__ == "__main__":
    unittest.main()
