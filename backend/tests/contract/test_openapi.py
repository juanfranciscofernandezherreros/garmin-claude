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
from backend.tests.contract.test_dashboard import Memoria, MemoriaPeso, llamar
from backend.tests.contract.test_plan_sync import RepoMemoria, ServicioPlan, correcto
from backend.tests.integration.entradas_sinteticas import respuesta_inventada

RAIZ = Path(__file__).resolve().parents[3]
CONTRATO = RAIZ / "specs" / "0091-backend-api-local" / "contracts" / "api-v1.md"
# Las dos rutas de documentación del contrato no se describen a sí mismas
DOCUMENTACION = {("get", "/api/v1/openapi.json"), ("get", "/api/v1/docs")}

# Spec 0098: las rutas del PDF no están en el contrato de la 0091; las prueba test_api_entrenamientos_pdf.py
RUTAS_PDF = {("post", "/api/v1/entrenamientos-pdf/interpretar"), ("post", "/api/v1/entrenamientos-pdf/publicaciones"),
             ("get", "/api/v1/entrenamientos-pdf/publicaciones"),
             ("post", "/api/v1/entrenamientos-pdf/publicaciones/{id}/programar")}

# Spec 0100: la del botón «Sincronizar» de PLAN tampoco; la prueba test_plan_garmin.py
RUTAS_PLAN_GARMIN = {("post", "/api/v1/plan-garmin/sincronizacion")}
# Spec 0106: cuenta y borrador del plan; su contrato está en specs/0106-amplify-multiusuario/contracts/api.md y las
# prueban test_multiusuario.py y test_aislamiento_multiusuario.py
RUTAS_0106 = {("get", "/api/v1/cuenta"), ("patch", "/api/v1/cuenta"), ("put", "/api/v1/cuenta/privacidad"),
              ("get", "/api/v1/plan/borrador"), ("delete", "/api/v1/plan/borrador"),
              ("put", "/api/v1/plan/borrador/{id}/{id}"), ("delete", "/api/v1/plan/borrador/{id}/{id}"),
              ("post", "/api/v1/plan/borrador/publicar"), ("post", "/api/v1/cuenta/exportacion"),
              ("get", "/api/v1/cuenta/exportacion"), ("post", "/api/v1/cuenta/eliminacion")}
RUTAS_0107 = {("post", "/api/v1/garmin-personal/comprobacion")}  # solo la cuenta propietaria; lee de Garmin


def sin_nombres(ruta):
    return re.sub(r"\{\w+\}", "{id}", ruta)


def rutas_del_contrato():
    """{(método, ruta)} de las dos tablas del contrato, con los parámetros sin nombre."""
    texto = CONTRATO.read_text(encoding="utf-8")
    rutas = set()
    for metodo, celda in re.findall(r"^\| (GET|POST|PUT|PATCH|DELETE) \| ([^|]+) \|", texto, re.M):
        rutas |= {(metodo.lower(), "/api/v1" + sin_nombres(r)) for r in re.findall(r"/[\w{}./]+", celda)}
    return rutas


def rutas_del_openapi(api):
    return {(m, sin_nombres(p)) for p, ops in api["paths"].items() for m in ops}


class OpenApiTest(unittest.TestCase):
    def setUp(self):
        self.app = crear_app()
        self.api = self.app.openapi()

    def test_mismas_rutas_que_el_contrato_mas_health(self):
        contrato = rutas_del_contrato()
        self.assertTrue(DOCUMENTACION <= contrato)
        self.assertEqual(rutas_del_openapi(self.api), (contrato - DOCUMENTACION) | RUTAS_PDF | RUTAS_PLAN_GARMIN | RUTAS_0106 | RUTAS_0107)

    def test_errores_con_la_forma_apierror_y_etiquetas(self):
        for ruta, operaciones in self.api["paths"].items():
            for metodo, op in operaciones.items():
                with self.subTest(ruta=ruta, metodo=metodo):
                    self.assertEqual(len(op["tags"]), 1)
                    self.assertIn("schema", op["responses"]["200"]["content"]["application/json"])
                    fallos = {k: v for k, v in op["responses"].items() if k not in ("200", "304")}  # 304 no es un error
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
DIA_PLAN = "plan/dias/2099-03-04"


def dashboard_inventado():
    """Respuesta completa con datos inventados: las vistas necesitan un plan entero."""
    return RESPUESTA


RESPUESTA = respuesta_inventada()
# (método, ruta, cuerpo válido, cuerpo que no cumple, estado de ese cuerpo)
CASOS = [
    ("GET", "health", None, None, None),
    ("GET", "dashboard", None, None, None),
    ("GET", "estado", None, None, None),
    ("GET", "vistas", None, None, None),
    ("GET", "vistas/actividad/1001", None, None, None),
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
    ("PUT", DIA_PLAN, "entrada", {"datos": {}}, 422),
    ("DELETE", DIA_PLAN, "borrado", None, None),
    ("GET", "peso", None, None, None),
    ("PUT", "peso/" + FECHA, {"kg": 70.5}, {"kg": 900}, 400),
    ("DELETE", "peso/" + FECHA, None, None, None),
    ("GET", "bascula", None, None, None),
    ("PUT", "bascula/" + FECHA, {"grasa": 20}, {"grasa": "20"}, 422),
    ("DELETE", "bascula/" + FECHA, None, None, None),
    ("POST", "sync", None, {"borrar": True}, 422),
    ("GET", "seguimiento", None, None, None),
    ("PUT", "seguimiento/" + FECHA, {"estado": "completado"}, {"rpe": 11}, 422),
    ("DELETE", "seguimiento/" + FECHA, None, None, None),
    ("GET", "recalculo", None, None, None),
    ("POST", "recalculo", None, None, None),
]


class CadaRutaTest(unittest.TestCase):
    def crear(self):
        notas, comidas = Memoria(["fecha", "texto"]), Memoria(["fecha", "momento", "texto"])
        notas.crear(FECHA, "inventado")
        comidas.crear(FECHA, 1, "inventado")
        peso = MemoriaPeso()
        peso.poner_bascula(FECHA, {"peso": 70.0})
        repo = RepoMemoria()
        app = crear_app(dashboard=dashboard_inventado, notas=notas, comidas=comidas, plan=ServicioPlan(repo),
                        sincronizar=Sincronizador(correcto), peso=peso)
        # Dobles locales: ni seguimiento ni recálculo llegan a la base o Garmin.
        from types import SimpleNamespace
        app.state.seguimiento = SimpleNamespace(listar=lambda: [], guardar=lambda fecha, datos: {"fecha": fecha, "datos": datos},
                                               borrar=lambda fecha: [])
        propuesta = {"estado": "sin_cambios", "motivo": "sintético", "cumplimiento": None,
                     "semaforo": "verde", "cambios": [], "garmin_fallos": 0}
        app.state.recalculo = SimpleNamespace(proponer=lambda: propuesta, aplicar=lambda: propuesta)
        return app, notas, comidas, repo, peso

    ENTRADA = {"t": "e", "label": "Inventado", "km": 5, "w": 0}

    def peticion(self, app, metodo, ruta, valido):
        """(url, cuerpo) de la petición válida; las del plan necesitan la versión leída."""
        url = "/api/v1/" + ruta
        if valido not in ("versión", "entrada", "borrado"):
            return url, valido
        if valido == "borrado":  # para borrar, primero tiene que existir
            version = llamar(app, "GET", "/api/v1/plan")[2]["version"]
            llamar(app, "PUT", url, {"expected_version": version, "datos": self.ENTRADA})
        version = llamar(app, "GET", "/api/v1/plan")[2]["version"]
        if valido == "borrado":
            return f"{url}?expected_version={version}", None
        cuerpo = {"expected_version": version, "datos": self.ENTRADA}
        if valido == "versión":
            cuerpo |= {"seccion": "dias", "clave": "2099-03-04"}
        return url, cuerpo

    def test_estan_todas_las_rutas(self):
        def plantilla(ruta):
            ruta = re.sub(r"^plan/dias/.+$", "plan/{id}/{id}", ruta.split("?")[0])
            return "/api/v1/" + re.sub(r"/(\d{4}-\d\d-\d\d|\d+)$", "/{id}", ruta)

        casos = {(m.lower(), plantilla(r)) for m, r, *_ in CASOS}
        self.assertEqual(casos, rutas_del_openapi(crear_app().openapi()) - RUTAS_PDF - RUTAS_PLAN_GARMIN - RUTAS_0106 - RUTAS_0107)

    def test_ficha_de_actividad_inexistente_o_con_id_invalido(self):
        """P16 (spec 0096): un id que no es de ninguna actividad da 404 y uno mal escrito 422, con la forma de error."""
        app = self.crear()[0]
        self.error(llamar(app, "GET", "/api/v1/vistas/actividad/999999999"), 404)
        for ruta in ("abc", "-1", "1.5", "9999999999999999"):
            with self.subTest(ruta):
                self.error(llamar(app, "GET", f"/api/v1/vistas/actividad/{ruta}"), 422)

    def test_exito_validacion_y_error_de_cada_ruta(self):
        for metodo, ruta, valido, invalido, estado_invalido in CASOS:
            with self.subTest(metodo=metodo, ruta=ruta):
                app, notas, comidas, repo, peso = self.crear()
                url, cuerpo = self.peticion(app, metodo, ruta, valido)
                r = llamar(app, metodo, url, cuerpo)
                self.assertEqual(r[0], 200, r[2])
                # protección: sin cabecera no se atiende ninguna
                self.error(llamar(app, metodo, url, cuerpo, x_notas=None), 403)
                if invalido is not None:
                    self.error(llamar(app, metodo, "/api/v1/" + ruta, invalido), estado_invalido)
                if ruta != "health":
                    self.romper(app, ruta, notas, comidas, repo, peso)
                    self.error(llamar(app, metodo, url, cuerpo), 503)

    def romper(self, app, ruta, notas, comidas, repo, peso):
        """La dependencia de esa ruta deja de estar disponible."""
        def falla(excepcion):
            def lanzar(*_, **__):
                raise excepcion
            return lanzar

        recurso = ruta.split("?")[0].split("/")[0]
        if recurso in ("dashboard", "estado", "vistas", "comparacion"):
            app.state.dashboard = falla(ErrorDashboard("sin datos"))
        elif recurso == "plan":
            repo.falla = PlanError("sin base")
            repo.cambiar = falla(PlanError("sin base"))
        elif recurso == "sync":
            app.state.sincronizar = falla(ErrorSincronizacion("sin Garmin"))
        elif recurso in ("peso", "bascula"):
            for nombre in ("listar", "poner", "quitar", "listar_bascula", "poner_bascula", "quitar_bascula"):
                setattr(peso, nombre, falla(ErrorLectura("sin base")))
        elif recurso == "seguimiento":
            for nombre in ("listar", "guardar", "borrar"):
                setattr(app.state.seguimiento, nombre, falla(ErrorLectura("sin base")))
        elif recurso == "recalculo":
            for nombre in ("proponer", "aplicar"):
                setattr(app.state.recalculo, nombre, falla(ErrorLectura("sin base")))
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
