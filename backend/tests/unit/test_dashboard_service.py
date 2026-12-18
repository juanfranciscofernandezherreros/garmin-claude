"""T016: el servicio compone lo mismo que la referencia guardada, sin base ni Garmin."""
import json
import unittest
from datetime import datetime, timezone

from app.domain import plan_formato

from app.domain.errors import ErrorDashboard, ErrorLectura
from app.services import dashboard_service as ds
from backend.tests.golden import referencia


class Datos:
    def __init__(self, bd=None, error=None):
        self.bd, self.error = bd, error

    def leer_todo(self):
        if self.error:
            raise ErrorLectura(self.error)
        return self.bd


class Plan:
    resolver = staticmethod(plan_formato.resolver)

    def __init__(self, plan, valido=True, error=None):
        self.plan, self.valido, self.error = plan, valido, error

    def leer(self):
        if self.error:
            raise ErrorLectura(self.error)
        return self.plan

    def es_valido(self, _):
        return self.valido


def bd_sintetica():
    return {"actividades": referencia._actividades(), "detalles": referencia._detalles(),
            "diario": referencia._diario(), "metricas": referencia._metricas(),
            "pesos": {"garmin": {"2026-11-25": 71.0, "2026-12-01": 70.6}, "manual": {"2026-12-03": 70.4}},
            "bascula": [], "sync": None}


def dependencias(**cambios):
    return {"datos": Datos(bd_sintetica()), "plan": Plan(referencia.plan_sintetico()), **cambios}


class ServicioTest(unittest.TestCase):
    def test_igual_que_el_dashboard_actual(self):
        ahora = datetime(2026, 12, 8, 10, 0, tzinfo=timezone.utc)
        with referencia._hoy_fijo():  # el entrenador calcula con «hoy»: el mismo día que la referencia
            r = ds.respuesta(ahora=ahora, **dependencias())
        salida = json.loads(r.model_dump_json())
        # referencia.construir_referencia() ejecuta hoy la referencia guardada con los mismos datos
        esperado = referencia.construir_referencia()
        self.assertEqual(salida["data"], esperado["D"])
        self.assertEqual(salida["details"], esperado["X"])
        self.assertEqual(salida["plan"], esperado["PL"])
        self.assertEqual(salida["generated_at"], "2026-12-08T10:00:00+00:00")
        self.assertEqual(salida["sync"], {"ultima": None, "estado": "desconocido"})
        self.assertEqual(list(salida), ["version", "generated_at", "data", "details", "plan", "sync", "capabilities", "estado_datos",
                                        "estado_plan"])

    def test_un_fallo_del_entrenador_no_para_el_dashboard(self):
        def roto(*_):
            raise RuntimeError("x")

        with self.assertLogs("garmin.api", "WARNING"):
            self.assertIsNone(ds.construir(entrenador=roto, **dependencias())[2]["coach"])

    def test_errores_que_se_pueden_ensenar(self):
        casos = [({"datos": Datos(error="sin red")}, "No se puede generar el dashboard: sin red."),
                 ({"datos": Datos({"actividades": []})}, "No hay actividades"),
                 ({"plan": Plan(None, error="sin red")}, "No se puede leer el plan"),
                 ({"plan": Plan(referencia.plan_sintetico(), valido=False)}, "errores de formato"),
                 ({"plan": Plan({"textos": {}})}, "faltan los textos")]
        for cambios, mensaje in casos:
            with self.subTest(mensaje=mensaje), self.assertRaisesRegex(ErrorDashboard, mensaje):
                ds.construir(**dependencias(**cambios))


if __name__ == "__main__":
    unittest.main()
