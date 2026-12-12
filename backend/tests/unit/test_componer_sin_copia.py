"""Spec 0096, P31 (T196): la copia JSON de entrada de `componer` normaliza las claves y no se puede quitar.

`DashboardResponse.details` es un `dict` sin tipo: en memoria sus claves pueden ser enteros (así las dan los datos
inventados de las fixtures). Sin la copia, las fichas de Actividad salían vacías: este es el caso que lo vigila.
"""
import copy
import unittest
from datetime import datetime

from backend.tests.golden import referencia as r
from app.services import vistas_service


class ComponerNormalizaClavesTest(unittest.TestCase):
    def entradas(self):
        bd = {"actividades": r._actividades(), "detalles": r._detalles(), "diario": r._diario(),
              "metricas": r._metricas(), "pesos": {"garmin": {"2026-11-25": 71.0}, "manual": {}}, "bascula": [],
              "sync": None}
        with r._hoy_fijo():
            out = r.componer(bd, r.plan_sintetico())
        return out["D"], out["X"], out["PL"]

    def test_detalles_con_clave_entera_dan_las_mismas_fichas_que_con_clave_de_texto(self):
        D, X, PL = self.entradas()
        con_texto = {str(k): v for k, v in X.items()}
        con_entero = {int(k): v for k, v in X.items()}
        momento = datetime(2026, 12, 8, 10, 0)
        a = vistas_service.componer(D, con_texto, PL, momento)["views"]["actividad"]["detalle"]
        b = vistas_service.componer(D, con_entero, PL, momento)["views"]["actividad"]["detalle"]
        self.assertTrue(any(f["zonas"] for f in a.values()), "el caso no prueba nada: sin zonas en ninguna ficha")
        self.assertEqual(a, b)

    def test_no_modifica_las_entradas(self):
        D, X, PL = self.entradas()
        antes = copy.deepcopy([D, X, PL])
        vistas_service.componer(D, X, PL, datetime(2026, 12, 8, 10, 0))
        self.assertEqual([D, X, PL], antes)


if __name__ == "__main__":
    unittest.main()
