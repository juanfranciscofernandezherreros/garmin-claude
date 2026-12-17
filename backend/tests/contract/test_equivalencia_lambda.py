"""Spec 0103, D2 (T050): la API local y la entrada de Lambda responden lo mismo a las mismas peticiones.

Dos aplicaciones con los mismos dobles en memoria (DATOS INVENTADOS): una en modo local, llamada como hoy por
127.0.0.1, y otra en modo lambda, llamada con el evento del puente de Amplify. Se compara estado y cuerpo de cada
respuesta, también los errores. Sin red, sin AWS y sin base.
"""
import base64
import gzip
import json
import os
import unittest
from unittest import mock

from app import lambda_handler as lh
from app.config import settings as s
from app.main import crear_app
from tests.contract.test_dashboard import Memoria, MemoriaPeso, fixture_dashboard, llamar
from tests.contract.test_plan_sync import RepoMemoria, ServicioPlan

ORIGEN = "https://garmin-claude.amplify.app"
LOCAL = {s.MODO_API: "local"}
LAMBDA = {s.MODO_API: "lambda", s.ORIGEN_API: ORIGEN}

# (método, ruta, cuerpo): lecturas, escrituras y errores de las operaciones que se pueden simular en memoria
OPERACIONES = [
    ("GET", "/api/v1/health", None),
    ("GET", "/api/v1/dashboard", None),
    ("GET", "/api/v1/notas", None),
    ("POST", "/api/v1/notas", {"fecha": "2026-01-05", "texto": "inventada"}),
    ("POST", "/api/v1/notas", {"fecha": "2026-02-30", "texto": "fecha imposible"}),
    ("POST", "/api/v1/notas", {"fecha": "2026-01-05"}),
    ("PATCH", "/api/v1/notas/1", {"texto": "cambiada"}),
    ("PATCH", "/api/v1/notas/99", {"texto": "no existe"}),
    ("GET", "/api/v1/notas", None),
    ("DELETE", "/api/v1/notas/1", None),
    ("DELETE", "/api/v1/notas/1", None),
    ("GET", "/api/v1/comidas", None),
    ("POST", "/api/v1/comidas", {"fecha": "2026-01-05", "momento": "comida", "texto": "inventada"}),
    ("POST", "/api/v1/comidas", {"fecha": "2026-01-05", "momento": "merienda-cena", "texto": "x"}),
    ("PATCH", "/api/v1/comidas/1", {"texto": "otra"}),
    ("GET", "/api/v1/comidas", None),
    ("GET", "/api/v1/peso", None),
    ("PUT", "/api/v1/peso/2026-01-05", {"kg": 70.25}),
    ("PUT", "/api/v1/peso/2026-01-05", {"kg": "setenta"}),
    ("PUT", "/api/v1/peso/2999-01-01", {"kg": 70}),
    ("GET", "/api/v1/peso", None),
    ("DELETE", "/api/v1/peso/2026-01-05", None),
    ("DELETE", "/api/v1/peso/2026-01-05", None),
    ("GET", "/api/v1/bascula", None),
    ("PUT", "/api/v1/bascula/2026-01-05", {"peso": 70.4, "grasa": 18.2}),
    ("GET", "/api/v1/bascula", None),
    ("GET", "/api/v1/plan", None),
    ("PUT", "/api/v1/plan/dias/2026-01-05", {"t": "e", "label": "Inventado", "km": 5, "w": 0}),
    ("GET", "/api/v1/no-existe", None),
    ("PUT", "/api/v1/health", None),
]
NO_DECLARADAS = {("GET", "/api/v1/no-existe"), ("PUT", "/api/v1/health")}


def app_con_dobles():
    return crear_app(dashboard=fixture_dashboard, notas=Memoria(["fecha", "texto"]),
                     comidas=Memoria(["fecha", "momento", "texto"]), peso=MemoriaPeso(),
                     plan=ServicioPlan(RepoMemoria()))


def por_lambda(app, metodo, ruta, cuerpo):
    datos = None if cuerpo is None else base64.b64encode(json.dumps(cuerpo).encode()).decode()
    cabeceras = {"x-notas": "1", "content-type": "application/json"}
    if metodo != "GET":
        cabeceras["origin"] = ORIGEN
    # Spec 0106: contrato privado v2 con la identidad del propietario; la cuenta se da por activa (sin base)
    r = lh.atender(app, {"method": metodo, "path": ruta, "query": "", "headers": cabeceras, "body": datos, "version": 2,
                         "identidad": {"user_id": 1, "rol": "propietario"}, "origen": "web",
                         "request_id": "0123456789abcdef"}, comprobar=lambda identidad: None)
    crudo = base64.b64decode(r["body"])
    if r["headers"].get("content-encoding") == "gzip":
        crudo = gzip.decompress(crudo)
    try:
        return r["statusCode"], json.loads(crudo)
    except ValueError:
        return r["statusCode"], crudo


class EquivalenciaTest(unittest.TestCase):
    def test_mismas_respuestas_en_local_y_en_lambda(self):
        with mock.patch.dict(os.environ, LOCAL):
            local = app_con_dobles()
        with mock.patch.dict(os.environ, LAMBDA):
            nube = app_con_dobles()
        for metodo, ruta, cuerpo in OPERACIONES:
            with self.subTest(operacion=f"{metodo} {ruta}"):
                with mock.patch.dict(os.environ, LOCAL):
                    estado, _, esperado = llamar(local, metodo, ruta, cuerpo)
                with mock.patch.dict(os.environ, LAMBDA):
                    obtenido = por_lambda(nube, metodo, ruta, cuerpo)
                if (metodo, ruta) in NO_DECLARADAS:  # spec 0106: en la nube, lo no declarado se deniega antes
                    self.assertEqual(obtenido[0], 403)
                    self.assertEqual(obtenido[1]["code"], "prohibido")
                    continue
                self.assertEqual(obtenido, (estado, esperado))

    def test_la_lista_cubre_lecturas_escrituras_y_errores(self):
        with mock.patch.dict(os.environ, LOCAL):
            local = app_con_dobles()
            estados = {llamar(local, m, r, c)[0] for m, r, c in OPERACIONES}
        self.assertTrue({200, 404, 422} <= estados, estados)


if __name__ == "__main__":
    unittest.main()
