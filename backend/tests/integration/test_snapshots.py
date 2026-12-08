"""T039: la instantánea de las apps es la misma que escribía ui/exportar_app.js, y la del reloj no lleva nulos.

DATOS INVENTADOS, relativos a hoy porque el exportador de JavaScript mira el reloj en algunos cálculos. Sin Node se
omite la comparación.
"""
import contextlib
import copy
import io
import json
import math
import os
import shutil
import subprocess
import tempfile
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path
from unittest import mock

import build_dashboard
import comprobar
from app.schemas.dashboard import DashboardResponse, SincronizacionResumen
from app.services import dashboard_service, snapshot_service, watch_snapshot
from backend.tests.golden import referencia
from backend.tests.unit.test_dashboard_service import Datos, Plan

RAIZ = Path(__file__).resolve().parents[3]
HOY = date.today()
GENERADO = f"{HOY.isoformat()}T10:30"


def _mover(texto, dias):
    return (date.fromisoformat(texto[:10]) + timedelta(days=dias)).isoformat() + texto[10:]


def entradas(variante="completa"):
    """(D, X, PL) como los del dashboard, con las fechas inventadas movidas hasta hoy."""
    dias = (HOY - date(2026, 12, 6)).days
    plan = referencia.plan_sintetico()
    lunes = HOY - timedelta(days=HOY.weekday() + 7)
    for i, semana in enumerate(plan["semanas"]):
        semana["lunes"] = (lunes + timedelta(days=7 * i)).isoformat()
    for i, carrera in enumerate(plan["carreras"]):
        carrera["fecha"] = (HOY + timedelta(days=30 + i)).isoformat()
    plan["carreras"][0]["nombre"] = "Media de prueba"
    plan["dias"] = {HOY.isoformat(): {"t": "r", "label": "Carrera Zara inventada", "km": 10, "w": 1},
                    (HOY + timedelta(days=1)).isoformat(): {"t": "q", "label": "Series 🔒", "km": 8, "w": 1, "locked": 1}}
    plan["textos"]["bloques"] = [{"desde": lunes.isoformat(), "hasta": (HOY + timedelta(days=20)).isoformat(),
                                  "nombre": "Bloque inventado", "texto": "Texto."}]
    plan["textos"]["articulos"] = [{
        "id": "prueba", "titulo": "Artículo inventado para las pruebas", "fecha": HOY.isoformat(),
        "resumen": "Texto de relleno que solo sirve para comprobar que la pestaña se pinta.",
        "bloques": [{"tipo": "parrafo", "texto": "Párrafo inventado."},
                    {"tipo": "fechas", "buscar": "series", "desde": HOY.isoformat()}]}]
    plan["textos"]["sin_deficit"] = [{"desde": HOY.isoformat(), "hasta": HOY.isoformat(), "motivo": "prueba"}]

    actividades = referencia._actividades()
    for a in actividades:
        a["startTimeLocal"] = _mover(a["startTimeLocal"], dias)
        a["activityId"] = int(a["activityId"])
    actividades.append({"activityId": 2000, "activityName": "", "activityType": {"typeKey": "strength_training"},
                        "startTimeLocal": f"{(HOY - timedelta(days=100)).isoformat()} 07:00:00", "duration": 3600})
    diario = {tipo: {_mover(f, dias): v for f, v in valores.items()} for tipo, valores in referencia._diario().items()}
    metricas = copy.deepcopy(referencia._metricas())
    for p in metricas["predicciones"]:
        p["calendarDate"] = _mover(p["calendarDate"], dias)
    metricas["predicciones"].insert(0, {**metricas["predicciones"][0],
                                        "calendarDate": (HOY - timedelta(days=120)).isoformat()})
    metricas["material"] = {"fecha": HOY.isoformat(), "zapatillas": [
        {"nombre": "Par inventado", "km": 650.0, "actividades": 40, "limite_km": 700},
        {"nombre": "Otro par", "km": 10.5, "actividades": 2, "limite_km": None}]}
    metricas["estado_entrenamiento"] = {"fecha": HOY.isoformat(), "codigo": "PRODUCTIVE_3", "tendencia": 2,
                                        "carga_aguda": 400, "carga_cronica": 380, "ratio": 1.1, "ratio_estado": "OPTIMAL"}
    metricas["equilibrio_carga"] = {"fecha": HOY.isoformat(), "codigo": "BALANCED", "filas": [
        {"clave": "baja", "valor": 300.5, "min": 200, "max": 400}, {"clave": "alta", "valor": 500, "min": 200, "max": 400},
        {"clave": "anaerobica", "valor": 0, "min": 50, "max": 150}]}
    bd = {"actividades": actividades, "detalles": {int(k): v for k, v in referencia._detalles().items()},
          "diario": diario, "metricas": metricas,
          "pesos": {"garmin": {_mover("2026-11-25", dias): 71.0}, "manual": {_mover("2026-12-03", dias): 70.4}},
          "bascula": [], "sync": datetime.now().astimezone()}
    if variante == "escasa":  # sin salud, sin métricas, sin peso y sin detalle
        bd.update(detalles={}, diario={tipo: {} for tipo in diario}, metricas={}, pesos={"garmin": {}, "manual": {}},
                  sync=None)
        bd["metricas"] = {"perfil": {"userData": {"weight": 70000}}}
    D, X, PL = dashboard_service.construir(datos=Datos(bd), plan=Plan(plan))
    if variante == "sin_entrenador":
        PL["coach"] = None
    return D, X, PL


def respuesta_inventada(variante="completa"):
    """La respuesta del dashboard con los datos inventados y dos actividades numeradas 1 y 2."""
    D, X, PL = entradas(variante)
    D = copy.deepcopy(D)
    D[0]["activityId"], D[1]["activityId"] = 1, 2
    return DashboardResponse(version="1", generated_at=GENERADO + ":00", data=D, details=X, plan=PL,
                             sync=SincronizacionResumen(), capabilities={})


def de_javascript(D, X, PL):
    with tempfile.TemporaryDirectory() as carpeta:
        entrada, salida = Path(carpeta) / "entrada.json", Path(carpeta) / "datos.json"
        entrada.write_text(json.dumps({"PL": PL, "D": D, "X": X, "generado": GENERADO, "hoy": HOY.isoformat()},
                                      ensure_ascii=False), encoding="utf-8")
        subprocess.run([shutil.which("node"), str(RAIZ / "ui" / "exportar_app.js"), str(entrada), str(salida)],
                       check=True, capture_output=True, timeout=120)
        return snapshot_service.completar(json.loads(salida.read_text(encoding="utf-8")))


def diferencias(esperado, obtenido, ruta="", salida=None):
    """Dónde no coinciden, sin enseñar valores enteros. Distingue 5 de 5.0 y «sin clave» de null."""
    salida = [] if salida is None else salida
    if len(salida) >= 25:
        return salida
    if isinstance(esperado, dict) and isinstance(obtenido, dict):
        for k in esperado.keys() | obtenido.keys():
            if k not in obtenido:
                salida.append(f"{ruta}.{k}: falta")
            elif k not in esperado:
                salida.append(f"{ruta}.{k}: sobra")
            else:
                diferencias(esperado[k], obtenido[k], f"{ruta}.{k}", salida)
    elif isinstance(esperado, list) and isinstance(obtenido, list) and len(esperado) == len(obtenido):
        for i, (a, b) in enumerate(zip(esperado, obtenido)):
            diferencias(a, b, f"{ruta}[{i}]", salida)
    elif type(esperado) is not type(obtenido) or (
            not math.isclose(esperado, obtenido, rel_tol=1e-12) if isinstance(esperado, float) else esperado != obtenido):
        salida.append(f"{ruta}: {str(esperado)[:80]!r} != {str(obtenido)[:80]!r}")
    return salida


@unittest.skipUnless(shutil.which("node"), "sin Node no se puede comparar con ui/exportar_app.js")
class EquivalenciaTest(unittest.TestCase):
    def test_igual_que_el_exportador_de_javascript(self):
        for variante in ("completa", "escasa", "sin_entrenador"):
            with self.subTest(variante=variante):
                D, X, PL = entradas(variante)
                obtenido = snapshot_service.offline(D, X, PL, GENERADO, HOY.isoformat())
                obtenido = json.loads(json.dumps(obtenido, ensure_ascii=False))
                self.assertEqual(diferencias(de_javascript(D, X, PL), obtenido), [])


class RelojTest(unittest.TestCase):
    def test_reducido_sin_nulos_sin_peso_y_pequeno(self):
        for variante in ("completa", "escasa", "sin_entrenador"):
            with self.subTest(variante=variante):
                D, X, PL = entradas(variante)
                ficheros, dias = watch_snapshot.reloj(snapshot_service.offline(D, X, PL, GENERADO, HOY.isoformat()))
                self.assertGreater(dias, 0)
                self.assertEqual(set(ficheros), {"hoy.json", "reloj.json", *(f"sem{s}.json" for s in range(5))})
                self.assertEqual(ficheros["reloj.json"]["v"], watch_snapshot.VERSION)
                for nombre, contenido in ficheros.items():
                    self.assertFalse(comprobar._hay_nulos(contenido), nombre)
                    self.assertFalse(set(comprobar._claves(contenido)) & comprobar.RELOJ_CLAVES_PROHIBIDAS, nombre)
                    texto = json.dumps(contenido, ensure_ascii=False)
                    self.assertLessEqual(len(texto.encode("utf-8")), comprobar.RELOJ_MAX_BYTES, nombre)


class DerivadasTest(unittest.TestCase):
    """Las cifras que antes calculaba Kotlin (T037), con una instantánea mínima inventada."""

    def setUp(self):
        self.datos = snapshot_service.completar({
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


class ContratoTest(unittest.TestCase):
    def test_version_la_misma_que_espera_la_app(self):
        datos_kt = (RAIZ / "android/app/src/main/java/com/misentrenamientos/nativa/datos/Datos.kt").read_text(encoding="utf-8")
        self.assertIn(f"const val VERSION_DATOS = {snapshot_service.VERSION}\n", datos_kt.replace("\r\n", "\n"))

    def test_no_lleva_nada_que_no_sea_de_la_app(self):
        D, X, PL = entradas()
        PL["bascula"] = [{"fecha": HOY.isoformat(), "grasa": 33.3}]
        datos = snapshot_service.offline(D, X, PL, GENERADO, HOY.isoformat())
        self.assertNotIn("bascula", datos)
        self.assertNotRegex(json.dumps(datos), r"postgres|password|garmin_tokens")


class GeneradorTest(unittest.TestCase):
    """build_dashboard escribe lo mismo en datos.json por el camino de siempre (Node) y por el nuevo (backend)."""

    @unittest.skipUnless(shutil.which("node"), "sin Node no hay camino de siempre")
    def test_los_dos_caminos_dan_lo_mismo(self):
        D, X, PL = entradas()
        momento, salidas = datetime.fromisoformat(GENERADO), []
        with tempfile.TemporaryDirectory() as carpeta:
            for camino in ("1", "0"):
                destino = Path(carpeta) / camino / "datos.json"
                destino.parent.mkdir()
                with mock.patch.object(build_dashboard, "ASSETS_APP", destino), \
                        mock.patch.dict(os.environ, {"GARMIN_LEGACY_DASHBOARD": camino}), \
                        contextlib.redirect_stdout(io.StringIO()):
                    self.assertTrue(build_dashboard.exportar_app(D, X, PL, momento))
                salidas.append(json.loads(destino.read_text(encoding="utf-8")))
        self.assertEqual(diferencias(*salidas), [])


if __name__ == "__main__":
    unittest.main()
