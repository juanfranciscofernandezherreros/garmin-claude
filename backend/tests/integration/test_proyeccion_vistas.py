"""Spec 0095 (T004/T005): la proyección de las vistas no depende de ninguna salida retirada. DATOS INVENTADOS.

Las cifras derivadas (antes de la app nativa) y el formato de `views` que sirve /api/v1/vistas se fijan aquí.
"""
import json
import unittest

from app.services import proyeccion_vistas
from backend.tests.integration.entradas_sinteticas import GENERADO, HOY, entradas

CLAVES = {"actividad", "agenda", "agendaDias", "calendarioComidas", "carreras", "comidaHoy", "forma", "generado",
          "hechas", "hoy", "kmSemanas", "nutricion", "planPestana", "resumen", "salud", "semanas", "version"}


class ProyeccionTest(unittest.TestCase):
    def test_claves_y_version_del_formato(self):
        for variante in ("completa", "escasa", "sin_entrenador"):
            with self.subTest(variante=variante):
                D, X, PL = entradas(variante)
                p = proyeccion_vistas.proyectar(D, X, PL, GENERADO, HOY.isoformat())
                self.assertEqual(set(p), CLAVES)
                self.assertEqual(p["version"], proyeccion_vistas.VERSION)
                self.assertEqual((p["generado"], p["hoy"]), (GENERADO, HOY.isoformat()))
                json.dumps(p, allow_nan=False)  # el navegador no lee NaN

    def test_no_lleva_nada_que_no_sea_de_la_web(self):
        D, X, PL = entradas()
        PL["bascula"] = [{"fecha": HOY.isoformat(), "grasa": 33.3}]
        p = proyeccion_vistas.proyectar(D, X, PL, GENERADO, HOY.isoformat())
        self.assertNotIn("bascula", p)
        self.assertNotRegex(json.dumps(p), r"postgres|password|garmin_tokens")

    def test_no_modifica_lo_que_recibe(self):
        D, X, PL = entradas()
        antes = json.dumps([D, X, PL], sort_keys=True)
        proyeccion_vistas.proyectar(D, X, PL, GENERADO, HOY.isoformat())
        self.assertEqual(json.dumps([D, X, PL], sort_keys=True), antes)


class DerivadasTest(unittest.TestCase):
    """Las cifras derivadas de la proyección, con una entrada mínima inventada."""

    def setUp(self):
        self.datos = proyeccion_vistas.completar({
            "agenda": [{"fecha": "2026-03-02", "hecho": True, "km": 5}, {"fecha": "2026-03-03", "hecho": True, "km": 0},
                       {"fecha": "2026-03-10", "hecho": False, "km": 7}],
            "semanas": [{"lunes": "2026-03-02", "km": 30}],
            "planPestana": {"mesDesde": "2026-03", "mesHasta": "2026-03"},
            "forma": {"pasos30": [{"pasos": 5250, "objetivo": 10000}, {"pasos": 10, "objetivo": 0}]},
            "actividad": {"lista": [{"carrera": True, "inicio": "2026-03-08 09:00:00", "distancia": 5500},
                                    {"carrera": False, "inicio": "2026-03-04 09:00:00", "distancia": 9000},
                                    {"carrera": True, "inicio": "2026-03-09 09:00:00", "distancia": 3000}],
                          "detalle": {"1": {"zonas": [[1, 30, 100], [2, 90, 120]]}, "2": {"zonas": []}}},
        })

    def test_tarjeta_de_hoy_o_la_de_manana(self):
        self.assertEqual([d["tarjeta"] for d in self.datos["agenda"]], ["2026-03-03", "2026-03-03", "2026-03-10"])

    def test_km_por_semana_previstos_y_hechos(self):
        km = self.datos["kmSemanas"]
        self.assertEqual(km["2026-02-23"], {"plan": 0, "hecho": 0})
        self.assertEqual(km["2026-03-02"], {"plan": 30, "hecho": 5.5})
        self.assertEqual(km["2026-03-09"], {"plan": 7, "hecho": 3})
        self.assertEqual(max(km), "2026-03-30")

    def test_porcentajes(self):
        self.assertEqual([r["pct"] for r in self.datos["forma"]["pasos30"]], [53, None])
        self.assertEqual(self.datos["actividad"]["detalle"]["1"]["zonasPct"], [25, 75])
        self.assertEqual(self.datos["actividad"]["detalle"]["2"]["zonasPct"], [])


if __name__ == "__main__":
    unittest.main()
