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


class VariasSesionesTest(unittest.TestCase):
    """Spec 0099 (SC-001 y SC-006): la previsión y dos publicaciones el mismo día son tres fichas estables."""

    def test_tres_fichas_y_los_totales_no_cambian_la_prevision(self):
        D, X, PL = entradas()
        sin = proyeccion_vistas.proyectar(D, X, PL, GENERADO, HOY.isoformat())
        # La carrera explícita de hoy es una previsión real, no un descanso que se sustituye al publicar (0099).
        fecha = HOY.isoformat()
        base, = sin["planPestana"]["diasPorFecha"][fecha]["sesiones"]
        self.assertEqual((base["id"], base["tipo"]), ("base-" + fecha, "r"))
        publicadas = [{"id": i, "fecha": fecha, "estado": estado, "nombre": "Series", "pasos": []}
                      for i, estado in (("uno", "programado"), ("dos", "programado"), ("tres", "resultado_desconocido"))]
        con = proyeccion_vistas.proyectar(D, X, PL, GENERADO, HOY.isoformat(), sesiones=publicadas)
        dia = con["planPestana"]["diasPorFecha"][fecha]
        self.assertEqual([s["id"] for s in dia["sesiones"]], ["base-" + fecha, "uno", "dos"])
        self.assertEqual([s["id"] for s in dia["pendientes"]], ["tres"])
        self.assertEqual(con["kmSemanas"], sin["kmSemanas"])  # publicar no cambia kilómetros ni objetivos
        json.dumps(con, allow_nan=False)

    def test_dos_actividades_sin_prevision_y_una_publicacion_sin_detalle(self):
        """SC-006 y SC-008: las dos actividades se alcanzan y el histórico sin pasos se declara incompleto."""
        D, X, PL = entradas()
        fecha = "2099-06-01"
        D += [{**D[0], "activityId": i, "startTimeLocal": fecha + " 08:00:00"} for i in (9001, 9002)]
        historica = {"id": "vieja", "fecha": fecha, "estado": "programado", "nombre": None, "pasos": None}
        dia = proyeccion_vistas.proyectar(D, X, PL, GENERADO, HOY.isoformat(),
                                          sesiones=[historica])["planPestana"]["diasPorFecha"][fecha]
        self.assertEqual(sorted(dia["actividadesIds"]), [9001, 9002])
        ficha, = dia["sesiones"]
        self.assertEqual((ficha["id"], ficha["detalleDisponible"], ficha["pasos"]), ("vieja", False, []))


if __name__ == "__main__":
    unittest.main()
