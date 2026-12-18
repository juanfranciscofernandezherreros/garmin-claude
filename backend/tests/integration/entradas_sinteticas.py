"""Entradas inventadas para las pruebas del backend y del frontend (spec 0095: antes, test_snapshots.py).

(D, X, PL) como los del dashboard, relativos a hoy porque algunos cálculos miran el reloj. Sin pruebas propias:
las usan las del backend y frontend/tests/fixtures/generar.py. DATOS INVENTADOS.
"""
import copy
import math
from datetime import date, datetime, timedelta
from pathlib import Path

from app.schemas.dashboard import DashboardResponse, SincronizacionResumen
from app.services import dashboard_service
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


def cuentas_multiusuario():
    """Escenario independiente por prueba con claves externas repetidas."""
    import json
    ruta = RAIZ / "backend/tests/fixtures/multiusuario.json"
    cuentas = json.loads(ruta.read_text(encoding="utf-8"))
    for nombre, cuenta in cuentas.items():
        cuenta.update(subject=f"prueba-{nombre}", actividades=[], plan=None)
        if nombre in ("P", "A", "B"):
            cuenta["actividades"].append(dict(id=71, fecha="2000-01-02", nombre=f"solo-{nombre}"))
            cuenta["plan"] = dict(huella="comun", texto=f"plan-{nombre}")
    return cuentas
