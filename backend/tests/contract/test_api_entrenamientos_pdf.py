"""Spec 0098: las dos rutas nuevas, sus defensas, su contrato y el aislamiento por usuario (con una base efímera)."""
import asyncio
import json
import unittest
import uuid

import comprobar
from app.integrations.ollama_local import IaNoDisponible
from app.main import crear_app
from app.repositories import entrenamientos_pdf as repo
from app.services.importador_pdf_entrenamientos import Importador
from app.services.publicacion_entrenamiento import Publicador
from backend.tests.contract.test_dashboard import llamar
from backend.tests.integration.pg_efimero import ESQUEMA, OTRO, BaseEfimera
from backend.tests.unit.dobles_pdf import RepoMemoria, ia
from backend.tests.unit.pdf_sintetico import RODAJE, SEMANAS, SERIES, calendario, pdf
from backend.tests.unit.test_publicacion_entrenamiento import GarminFalso, error_http

CARGA = "/api/v1/entrenamientos-pdf/interpretar"
CREAR = "/api/v1/entrenamientos-pdf/publicaciones"
PDF = pdf([calendario("CLUB INVENTADO - ENERO 2099", SEMANAS, {(0, 1): RODAJE, (1, 2): SERIES})])


def aplicacion(repositorio, garmin, respuesta=ia):
    return crear_app(dashboard=lambda: {}, importador=Importador(repositorio, respuesta),
                     publicador=Publicador(repositorio, garmin))


def cargar(app, datos=PDF, **cabeceras):
    return llamar(app, "POST", CARGA, datos, **{"content_type": "application/pdf", **cabeceras})


def confirmar(importacion, sesion, **cambios):
    return {"importacionId": importacion, "sesionId": sesion["id"], "confirmada": True,
            "entrenamiento": {"nombre": sesion["nombre"], "fecha": sesion["fecha"], "deporte": "carrera",
                              "pasos": sesion["pasos"]}, **cambios}


def sin_longitud(app, ruta):
    """El estado de una petición sin Content-Length."""
    mensajes = []
    scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": "POST", "scheme": "http",
             "path": ruta, "raw_path": ruta.encode(), "query_string": b"", "root_path": "",
             "headers": [(b"host", b"127.0.0.1:5182"), (b"x-notas", b"1"), (b"content-type", b"application/pdf")],
             "client": ("127.0.0.1", 50000), "server": ("127.0.0.1", 5182)}

    async def recibir():
        return {"type": "http.request", "body": PDF, "more_body": False}

    async def enviar(m):
        mensajes.append(m)

    asyncio.run(app(scope, recibir, enviar))
    return next(m["status"] for m in mensajes if m["type"] == "http.response.start")


class RutasTest(unittest.TestCase):
    def setUp(self):
        self.repo, self.garmin = RepoMemoria(), GarminFalso()
        self.app = aplicacion(self.repo, self.garmin)

    def test_cargar_y_publicar(self):
        estado, cabeceras, cuerpo = cargar(self.app)
        self.assertEqual((estado, cabeceras["cache-control"]), (200, "no-store"))
        self.assertEqual([s["destacada"] for s in cuerpo["sesiones"]], [False, True])
        self.assertNotIn("evidencia", json.dumps(cuerpo))
        self.assertEqual(self.garmin.conexiones, 0)
        datos = confirmar(cuerpo["importacionId"], cuerpo["sesiones"][1])
        clave = str(uuid.uuid4())
        for _ in range(2):
            estado, _, r = llamar(self.app, "POST", CREAR, datos, idempotency_key=clave)
            self.assertEqual((estado, r["estado"], r["idempotencyKey"]), (200, "programado", clave))
        self.assertEqual(len(self.garmin.cliente.subidas), 1)

    def test_defensas_locales(self):
        for cabeceras in ({"x_notas": None}, {"host": "ejemplo.com"}, {"origin": "http://ejemplo.com"}):
            with self.subTest(cabeceras=cabeceras):
                self.assertEqual(cargar(self.app, **cabeceras)[0], 403)
                self.assertEqual(llamar(self.app, "POST", CREAR, {}, **cabeceras)[0], 403)
        estado, cabeceras, _ = llamar(self.app, "OPTIONS", CREAR, origin="http://127.0.0.1:5180",
                                      access_control_request_method="POST",
                                      access_control_request_headers="idempotency-key,x-notas,content-type")
        self.assertEqual(estado, 200)
        self.assertIn("idempotency-key", cabeceras["access-control-allow-headers"].lower())

    def test_limite_solo_en_la_ruta_del_pdf(self):
        limite = PDF + b" " * (10_000_000 - len(PDF))
        self.assertEqual(cargar(self.app, limite)[0], 200)
        self.assertEqual(cargar(self.app, limite + b" ")[0], 413)
        self.assertEqual(sin_longitud(self.app, CARGA), 400)
        for ruta in (CREAR, "/api/v1/notas"):
            self.assertEqual(llamar(self.app, "POST", ruta, b" " * 20_001)[0], 400, ruta)

    def test_errores_de_carga(self):
        self.assertEqual(cargar(self.app, content_type="application/json")[0], 400)
        estado, _, cuerpo = cargar(self.app, b"%PDF-1.4 roto")
        self.assertEqual((estado, cuerpo["code"]), (400, "pdf_no_valido"))
        vacio = pdf([calendario("ENERO 2099", SEMANAS, {(0, 0): ["Descanso"]})])
        self.assertEqual(cargar(self.app, vacio)[0], 422)

        def sin_ia(_):
            raise IaNoDisponible("La IA local no está disponible.")
        estado, _, cuerpo = cargar(aplicacion(self.repo, self.garmin, sin_ia))
        self.assertEqual((estado, cuerpo["code"]), (503, "sin_ia"))
        self.assertEqual(self.garmin.conexiones, 0)

    def test_publicacion_no_valida(self):
        cuerpo = cargar(self.app)[2]
        datos = confirmar(cuerpo["importacionId"], cuerpo["sesiones"][1])
        clave = str(uuid.uuid4())
        entrenamiento = datos["entrenamiento"]
        casos = [(400, {**datos, "confirmada": False}), (400, {k: v for k, v in datos.items() if k != "confirmada"}),
                 (422, {**datos, "extra": 1}), (422, {**datos, "entrenamiento": {**entrenamiento, "deporte": "bici"}}),
                 (422, {**datos, "entrenamiento": {**entrenamiento, "pasos": []}}),
                 (404, {**datos, "sesionId": str(uuid.uuid4())})]
        for esperado, peticion in casos:
            with self.subTest(esperado=esperado):
                estado, _, r = llamar(self.app, "POST", CREAR, peticion, idempotency_key=clave)
                self.assertEqual(estado, esperado)
                self.assertIn("code", r)
        self.assertEqual(llamar(self.app, "POST", CREAR, datos)[0], 422)  # sin Idempotency-Key
        self.assertEqual(self.garmin.conexiones, 0)

    def test_contrato_openapi(self):
        api = self.app.openapi()
        carga, crear = api["paths"][CARGA]["post"], api["paths"][CREAR]["post"]
        self.assertEqual(carga["requestBody"]["content"]["application/pdf"]["schema"],
                         {"type": "string", "format": "binary"})
        self.assertEqual([p["name"] for p in crear["parameters"]], ["Idempotency-Key"])
        for op in (carga, crear):
            for estado, r in op["responses"].items():
                if estado != "200":
                    self.assertEqual(r["content"]["application/json"]["schema"],
                                     {"$ref": "#/components/schemas/ApiError"}, estado)
        for nombre in ("PublicacionPdf", "EntrenamientoPdf", "PasoPdf"):
            self.assertIs(api["components"]["schemas"][nombre]["additionalProperties"], False, nombre)
        _, generado = comprobar._api_generada()
        self.assertEqual(comprobar.OPENAPI_V1.read_text(encoding="utf-8"), generado)


class UsuariosTest(BaseEfimera):
    """La base de verdad (desechable): lo de un usuario no existe para otro y lo caducado se borra."""

    def setUp(self):  # las dos pruebas publican la misma sesión: cada una parte de un plan vacío (spec 0099)
        self.sql("DELETE FROM garmin.plan_sesiones")

    def test_aislamiento_y_caducidad(self):
        self.aplicar(ESQUEMA)  # se puede volver a aplicar
        garmin = GarminFalso()
        app = aplicacion(repo, garmin)
        cuerpo = cargar(app)[2]
        datos = confirmar(cuerpo["importacionId"], cuerpo["sesiones"][1])
        clave = str(uuid.uuid4())
        with self.como(OTRO):
            self.assertEqual(llamar(app, "POST", CREAR, datos, idempotency_key=clave)[0], 404)
        self.assertEqual(garmin.conexiones, 0)
        self.assertEqual(llamar(app, "POST", CREAR, datos, idempotency_key=clave)[2]["estado"], "programado")
        estado, _, repetida = llamar(app, "POST", CREAR, datos, idempotency_key=str(uuid.uuid4()))
        self.assertEqual((estado, repetida["duplicada"], len(garmin.cliente.subidas)), (200, True, 1))
        self.sql("UPDATE garmin.importaciones_pdf SET creada_en = now() - interval '2 days', "
                 "expira_en = now() - interval '1 day'")
        otra = llamar(app, "POST", CREAR, {**datos, "sesionId": cuerpo["sesiones"][0]["id"]},
                      idempotency_key=str(uuid.uuid4()))
        self.assertEqual(otra[0], 404)
        self.assertEqual(self.sql("SELECT count(*) FROM garmin.sesiones_pdf")[0][0], 0)
        # el resultado de lo publicado sigue ahí aunque la importación haya caducado
        self.assertEqual(llamar(app, "POST", CREAR, datos, idempotency_key=clave)[2]["estado"], "programado")

    def test_reintentar_la_programacion_en_la_base(self):
        app = aplicacion(repo, GarminFalso(programar=error_http(400)))
        cuerpo = cargar(app)[2]
        datos, clave = confirmar(cuerpo["importacionId"], cuerpo["sesiones"][1]), str(uuid.uuid4())
        self.assertEqual(llamar(app, "POST", CREAR, datos, idempotency_key=clave)[2]["estado"], "creado_sin_programar")
        garmin = GarminFalso()
        app, ruta = aplicacion(repo, garmin), f"{CREAR}/{clave}/programar"
        with self.como(OTRO):
            self.assertEqual(llamar(app, "POST", ruta)[0], 404)
        for _ in range(2):
            self.assertEqual(llamar(app, "POST", ruta)[2]["estado"], "programado")
        self.assertEqual((garmin.cliente.subidas, len(garmin.cliente.programadas)), ([], 1))

if __name__ == "__main__":
    unittest.main()
