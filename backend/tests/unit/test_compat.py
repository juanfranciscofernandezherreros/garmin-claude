"""T045: las rutas antiguas delegan en los mismos casos de uso y la frontera MCP sigue aislada."""
import unittest

from app.domain.errors import ErrorDashboard, ErrorLectura, ErrorSincronizacion
from app.main import crear_app
from backend.tests.contract.test_dashboard import SECRETO, Memoria, fixture_dashboard, llamar
from backend.tests.integration.test_snapshots import respuesta_inventada
from backend.tests.unit.test_architecture import APP, ficheros, importaciones

FECHA = "2026-01-05"


class Base(unittest.TestCase):
    def setUp(self):
        self.notas, self.comidas = Memoria(["fecha", "texto"]), Memoria(["fecha", "momento", "texto"])
        self.app = crear_app(dashboard=fixture_dashboard, notas=self.notas, comidas=self.comidas,
                             sincronizar=lambda: {"estado": "ok", "resumen": "Sync OK (inventado)"})

    def pedir(self, metodo, ruta, cuerpo=None, **cabeceras):
        estado, _, contenido = llamar(self.app, metodo, ruta, cuerpo, **cabeceras)
        return estado, contenido


class CompatibilidadTest(Base):
    def test_datos_con_la_forma_de_siempre(self):
        respuesta = respuesta_inventada()  # un plan completo: las vistas se calculan con él
        self.app = crear_app(dashboard=lambda: respuesta)
        estado, cuerpo = self.pedir("GET", "/api/datos")
        self.assertEqual(estado, 200)
        self.assertEqual(set(cuerpo), {"D", "X", "PL", "V", "leido"})
        self.assertEqual([r["activityId"] for r in cuerpo["D"]], [r["activityId"] for r in respuesta.data])
        # Las vistas que la página pinta (T058), sin repetir lo que ya va en D y X
        self.assertEqual(set(cuerpo["V"]["actividad"]), {"periodos", "detalle"})
        self.assertEqual(set(cuerpo["V"]["actividad"]["detalle"]["1"]), {"kpis", "zonasPct", "sp"})
        self.assertIn("coherencia", cuerpo["V"])
        self.assertRegex(cuerpo["leido"], r"^\d\d/\d\d/\d{4} \d\d:\d\d$")

    def test_notas_listas_sueltas_sobre_los_mismos_datos(self):
        estado, creada = self.pedir("POST", "/api/notas", {"fecha": FECHA, "texto": " inventado "})
        self.assertEqual((estado, creada), (200, [{"id": 1, "fecha": FECHA, "texto": "inventado"}]))
        self.assertEqual(self.pedir("GET", "/api/notas")[1], creada)
        self.assertEqual(self.pedir("GET", "/api/v1/notas")[1], {"items": creada})
        self.assertEqual(self.pedir("PATCH", "/api/notas/1", {"texto": "otro"})[1][0]["texto"], "otro")
        self.assertEqual(self.pedir("DELETE", "/api/notas/1")[0], 200)
        self.assertEqual(self.pedir("DELETE", "/api/notas/1"), (404, {"error": "Esa nota ya no existe."}))

    def test_comidas(self):
        estado, creada = self.pedir("POST", "/api/comidas", {"fecha": FECHA, "momento": 3, "texto": "inventado"})
        self.assertEqual((estado, creada[0]["momento"]), (200, 3))
        self.assertEqual(self.pedir("PATCH", "/api/comidas/1", {"momento": 4, "texto": "x"})[1][0]["momento"], 4)
        self.assertEqual(self.pedir("GET", "/api/comidas")[1][0]["texto"], "x")
        self.assertEqual(self.pedir("DELETE", "/api/comidas/1")[0], 200)

    def test_errores_con_el_mensaje_de_siempre(self):
        casos = [
            ("POST", "/api/notas", {"fecha": FECHA}, 400, "El texto debe tener entre 1 y 2000 caracteres."),
            ("POST", "/api/notas", {"fecha": "ayer", "texto": "x"}, 400, "La fecha no es válida."),
            ("POST", "/api/notas", b"no es json", 400, "Datos no válidos."),
            ("POST", "/api/notas", b"[1]", 400, "Datos no válidos."),
            ("POST", "/api/notas", None, 400, "Petición vacía o demasiado grande."),
            ("POST", "/api/notas", b"x" * 20001, 400, "Petición vacía o demasiado grande."),
            ("POST", "/api/comidas", {"fecha": FECHA, "momento": "1", "texto": "x"}, 400,
             "El momento del día no es válido."),
            ("PATCH", "/api/notas/abc", {"texto": "x"}, 404, "No existe."),
            ("GET", "/api/otra", None, 404, "No existe."),
            ("GET", "/api/notas/1", None, 405, "Operación no válida."),
        ]
        for metodo, ruta, cuerpo, estado, mensaje in casos:
            with self.subTest(ruta=ruta, estado=estado, mensaje=mensaje):
                self.assertEqual(self.pedir(metodo, ruta, cuerpo), (estado, {"error": mensaje}))

    def test_mismas_defensas(self):
        denegada = (403, {"error": "Petición no permitida."})
        self.assertEqual(self.pedir("GET", "/api/notas", x_notas=None), denegada)
        self.assertEqual(self.pedir("GET", "/api/notas", host="ejemplo.com"), denegada)
        self.assertEqual(self.pedir("POST", "/api/sincronizar", origin="http://ejemplo.com"), denegada)

    def test_sincronizar(self):
        self.assertEqual(self.pedir("POST", "/api/sincronizar"), (200, {"ok": True, "resumen": "Sync OK (inventado)"}))

    def test_fallos_sin_secretos(self):
        def lanzar(excepcion):
            def f(*_):
                raise excepcion
            return f

        for excepcion, estado in ((ErrorSincronizacion("Garmin no ha respondido."), 503),
                                  (RuntimeError(SECRETO), 500)):
            self.app.state.sincronizar = lanzar(excepcion)
            codigo, cuerpo = self.pedir("POST", "/api/sincronizar")
            self.assertEqual(codigo, estado)
            self.assertNotIn("secreto", str(cuerpo))
        self.notas.listar = lanzar(ErrorLectura("sin red"))
        self.assertEqual(self.pedir("GET", "/api/notas"), (503, {"error": "Sin conexión con la base: sin red."}))
        self.app.state.dashboard = lanzar(ErrorDashboard("No hay actividades."))
        self.assertEqual(self.pedir("GET", "/api/datos"), (503, {"error": "No hay actividades."}))

    def test_documentacion_antigua_lleva_a_la_nueva(self):
        estado, cabeceras, _ = llamar(self.app, "GET", "/api/docs", x_notas=None)
        self.assertEqual((estado, cabeceras["location"]), (307, "/api/v1/docs"))
        self.assertEqual(self.pedir("GET", "/api/openapi.json")[1], self.pedir("GET", "/api/v1/openapi.json")[1])

    def test_compat_no_toca_la_base_ni_garmin(self):
        modulos = set(importaciones(APP / "api" / "compat.py"))
        self.assertFalse([m for m in modulos if m.startswith(("app.repositories", "app.integrations", "pg8000"))])


class FronteraMcpTest(unittest.TestCase):
    def test_sin_dependencias_y_sin_nadie_que_la_importe(self):
        frontera = APP / "integrations" / "mcp_boundary.py"
        self.assertEqual(list(importaciones(frontera)), ["typing"])
        for f in ficheros(APP):
            self.assertNotIn("app.integrations.mcp_boundary", list(importaciones(f)), f.name)


if __name__ == "__main__":
    unittest.main()
