"""T045 y SC-002: el OpenAPI generado coincide con el contrato y cada ruta tiene éxito, validación y error.

Sin red, sin base y sin Garmin: repositorios en memoria y ejecutor falso.
"""
import json
import re
import unittest
from pathlib import Path

import comprobar
from app.domain.errors import ErrorDashboard, ErrorLectura, ErrorSincronizacion, PlanError
from app.main import crear_app
from app.services.sync_launcher import Sincronizador
from backend.tests.contract.test_dashboard import Memoria, fixture_dashboard, llamar
from backend.tests.contract.test_plan_sync import RepoMemoria, ServicioPlan, correcto
from backend.tests.integration.test_snapshots import respuesta_inventada

RAIZ = Path(__file__).resolve().parents[3]
CONTRATO = RAIZ / "specs" / "0089-separacion-backend-frontend" / "contracts" / "api-v1.md"
# Las dos rutas de documentación del contrato no se describen a sí mismas
DOCUMENTACION = {("get", "/api/v1/openapi.json"), ("get", "/api/v1/docs")}


def rutas_del_contrato():
    """{(método, ruta)} de la tabla «Recursos», con {id} sin nombre."""
    texto = CONTRATO.read_text(encoding="utf-8")
    tabla = texto.split("## Recursos", 1)[1].split("\n## ", 1)[0]
    rutas = set()
    for metodos, ruta in re.findall(r"^\| ([A-Z/]+) \| `([^`]+)` \|", tabla, re.M):
        rutas |= {(m.lower(), ruta) for m in metodos.split("/")}
    return rutas


def rutas_del_openapi(api):
    return {(m, re.sub(r"\{\w+\}", "{id}", p)) for p, ops in api["paths"].items() for m in ops}


class OpenApiTest(unittest.TestCase):
    def setUp(self):
        self.app = crear_app()
        self.api = self.app.openapi()

    def test_mismas_rutas_que_el_contrato_mas_health(self):
        contrato = rutas_del_contrato()
        self.assertTrue(DOCUMENTACION <= contrato)
        self.assertEqual(rutas_del_openapi(self.api), contrato - DOCUMENTACION)

    def test_errores_con_la_forma_apierror_y_etiquetas(self):
        for ruta, operaciones in self.api["paths"].items():
            for metodo, op in operaciones.items():
                with self.subTest(ruta=ruta, metodo=metodo):
                    self.assertEqual(len(op["tags"]), 1)
                    self.assertIn("schema", op["responses"]["200"]["content"]["application/json"])
                    fallos = {k: v for k, v in op["responses"].items() if k != "200"}
                    self.assertTrue(fallos)
                    for estado, r in fallos.items():
                        esquema = r["content"]["application/json"]["schema"]
                        self.assertEqual(esquema, {"$ref": "#/components/schemas/ApiError"}, estado)
        self.assertNotIn("HTTPValidationError", self.api["components"]["schemas"])

    def test_servidor_local_y_cabecera(self):
        self.assertEqual(self.api["servers"], [{"url": "http://127.0.0.1:5182"}])
        self.assertEqual(self.api["components"]["securitySchemes"]["cabeceraLocal"]["name"], "X-Notas")

    def test_el_fichero_versionado_es_el_generado(self):
        _, generado = comprobar._api_generada()
        self.assertEqual(comprobar.OPENAPI_V1.read_text(encoding="utf-8"), generado)

    def test_openapi_pide_la_cabecera(self):
        self.assertEqual(llamar(self.app, "GET", "/api/v1/openapi.json")[0], 200)
        self.assertEqual(llamar(self.app, "GET", "/api/v1/openapi.json", x_notas=None)[0], 403)

    def test_swagger_local_sin_cabecera_y_solo_con_host_local(self):
        estado, cabeceras, pagina = llamar(self.app, "GET", "/api/v1/docs", x_notas=None)
        self.assertEqual(estado, 200)
        self.assertIn("text/html", cabeceras["content-type"])
        pagina = pagina.decode("utf-8")
        self.assertNotRegex(pagina, r"(src|href)=\"https?://")
        for fichero in re.findall(r"(?:src|href)=\"([^\"]+)\"", pagina):
            self.assertEqual(llamar(self.app, "GET", fichero, x_notas=None)[0], 200, fichero)
        self.assertEqual(llamar(self.app, "GET", "/api/v1/docs", x_notas=None, host="ejemplo.com")[0], 403)
        self.assertEqual(llamar(self.app, "GET", "/api/v1/docs", origin="http://ejemplo.com")[0], 403)


FECHA = "2026-01-05"


def dashboard_inventado():
    """Respuesta completa con datos inventados: las vistas necesitan un plan entero."""
    return RESPUESTA


RESPUESTA = respuesta_inventada()
# (método, ruta, cuerpo válido, cuerpo que no cumple, estado de ese cuerpo)
CASOS = [
    ("GET", "health", None, None, None),
    ("GET", "dashboard", None, None, None),
    ("GET", "vistas", None, None, None),
    ("GET", "comparacion?a=1&b=2", None, None, None),
    ("GET", "notas", None, None, None),
    ("POST", "notas", {"fecha": FECHA, "texto": "inventado"}, {"fecha": FECHA}, 422),
    ("PATCH", "notas/1", {"texto": "otro"}, {"texto": ""}, 400),
    ("DELETE", "notas/1", None, None, None),
    ("GET", "comidas", None, None, None),
    ("POST", "comidas", {"fecha": FECHA, "momento": 1, "texto": "inventado"},
     {"fecha": FECHA, "momento": 9, "texto": "x"}, 400),
    ("PATCH", "comidas/1", {"momento": 2, "texto": "otro"}, {"momento": "2", "texto": "x"}, 422),
    ("DELETE", "comidas/1", None, None, None),
    ("GET", "plan", None, None, None),
    ("PATCH", "plan", "versión", {"seccion": "dias"}, 422),
    ("POST", "sync", None, {"borrar": True}, 422),
]


class CadaRutaTest(unittest.TestCase):
    def crear(self):
        notas, comidas = Memoria(["fecha", "texto"]), Memoria(["fecha", "momento", "texto"])
        notas.crear(FECHA, "inventado")
        comidas.crear(FECHA, 1, "inventado")
        repo = RepoMemoria()
        app = crear_app(dashboard=dashboard_inventado, notas=notas, comidas=comidas, plan=ServicioPlan(repo),
                        sincronizar=Sincronizador(correcto))
        return app, notas, comidas, repo

    def cuerpo(self, app, valido):
        if valido != "versión":
            return valido
        version = llamar(app, "GET", "/api/v1/plan")[2]["version"]
        return {"expected_version": version, "seccion": "dias", "clave": "2099-03-04",
                "datos": {"t": "e", "label": "Inventado", "km": 5, "w": 0}}

    def test_estan_todas_las_rutas(self):
        casos = {(m.lower(), "/api/v1/" + re.sub(r"/\d+$", "/{id}", r.split("?")[0])) for m, r, *_ in CASOS}
        self.assertEqual(casos, rutas_del_openapi(crear_app().openapi()))

    def test_exito_validacion_y_error_de_cada_ruta(self):
        for metodo, ruta, valido, invalido, estado_invalido in CASOS:
            with self.subTest(metodo=metodo, ruta=ruta):
                app, notas, comidas, repo = self.crear()
                url = "/api/v1/" + ruta
                r = llamar(app, metodo, url, self.cuerpo(app, valido))
                self.assertEqual(r[0], 200, r[2])
                # protección: sin cabecera no se atiende ninguna
                self.error(llamar(app, metodo, url, valido if valido != "versión" else {}, x_notas=None), 403)
                if invalido is not None:
                    self.error(llamar(app, metodo, url, invalido), estado_invalido)
                if ruta != "health":
                    self.romper(app, ruta, notas, comidas, repo)
                    self.error(llamar(app, metodo, url, self.cuerpo_roto(valido)), 503)

    def cuerpo_roto(self, valido):
        if valido != "versión":
            return valido
        return {"expected_version": "0", "seccion": "dias", "clave": "2099-03-04", "datos": {}}

    def romper(self, app, ruta, notas, comidas, repo):
        """La dependencia de esa ruta deja de estar disponible."""
        def falla(excepcion):
            def lanzar(*_, **__):
                raise excepcion
            return lanzar

        recurso = ruta.split("?")[0].split("/")[0]
        if recurso in ("dashboard", "vistas", "comparacion"):
            app.state.dashboard = falla(ErrorDashboard("sin datos"))
        elif recurso == "plan":
            repo.falla = PlanError("sin base")
            repo.cambiar = falla(PlanError("sin base"))
        elif recurso == "sync":
            app.state.sincronizar = falla(ErrorSincronizacion("sin Garmin"))
        else:
            memoria = notas if recurso == "notas" else comidas
            for nombre in ("listar", "crear", "cambiar", "borrar"):
                setattr(memoria, nombre, falla(ErrorLectura("sin base")))

    def error(self, respuesta, estado):
        self.assertEqual(respuesta[0], estado, respuesta[2])
        self.assertEqual(set(respuesta[2]), {"code", "message", "request_id", "field_errors"})
        self.assertNotIn("secreto", json.dumps(respuesta[2]))


if __name__ == "__main__":
    unittest.main()
