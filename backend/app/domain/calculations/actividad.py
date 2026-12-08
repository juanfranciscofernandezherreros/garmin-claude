"""Sección Actividad (spec 0089, T015). Traslado de ui/actividad.js.

Sin cambios de lógica. Solo stdlib. Recibe las actividades y la fecha de hoy como argumentos (en el JS
se leen del reloj y de D). Equivalencia probada con casos_actividad.json.
"""
import math
from datetime import date, timedelta

from app.domain.calculations.plan_diario import _redondeo_js


def run_js(tipo):
    """RUN() de formato.js: solo carreras a pie «running» y «treadmill_running»."""
    return tipo in ("running", "treadmill_running")


def _gt(v, limite):
    """v > limite con la semántica de JavaScript: null o ausente nunca es mayor."""
    return v is not None and v > limite


def _iso(d):
    return d.isoformat()


def corte_periodo(dias, hoy):
    """Fecha de corte de un periodo de «dias» días (0 = todo, con cadena vacía)."""
    return _iso(date.fromisoformat(hoy) - timedelta(days=dias)) if dias else ""


def filtrar_actividades(D, dias, tipo, hoy):
    """Actividades del periodo y del tipo ('all' = todos)."""
    c = corte_periodo(dias, hoy)
    return [r for r in D if (tipo == "all" or r["type"] == tipo) and r["startTimeLocal"][:10] >= c]


def tipos_periodo(D, dias, hoy):
    """Total de actividades del periodo y [tipo, número] de más a menos."""
    c = corte_periodo(dias, hoy)
    base = [r for r in D if r["startTimeLocal"][:10] >= c]
    n = {}
    for r in base:
        n[r["type"]] = n.get(r["type"], 0) + 1
    return {"total": len(base), "tipos": [[t, c] for t, c in sorted(n.items(), key=lambda kv: -kv[1])]}


def totales_actividades(R0):
    """Totales de la cabecera: sesiones, días activos, km, horas, kcal, ritmo de carrera (rk en rt)."""
    runs = [r for r in R0 if run_js(r["type"]) and _gt(r.get("distance"), 0)]
    return {
        "n": len(R0),
        "dias": len({r["startTimeLocal"][:10] for r in R0}),
        "km": sum((r.get("distance") or 0) for r in R0) / 1000,
        "horas": sum((r.get("duration") or 0) for r in R0) / 3600,
        "kcal": sum((r.get("calories") or 0) for r in R0),
        "rk": sum(r["distance"] for r in runs),
        "rt": sum(r["duration"] for r in runs),
        "carreras": len(runs),
    }


def _lunes(fecha):
    d = date.fromisoformat(fecha[:10])
    return _iso(d - timedelta(days=d.weekday()))


def volumen_semanal_act(R0, met):
    """Volumen por semana (lunes) en km, horas o sesiones: [[lunes, valor], …] ordenado."""
    W = {}
    for r in R0:
        w = _lunes(r["startTimeLocal"])
        if met == "km":
            x = (r.get("distance") or 0) / 1000
        elif met == "h":
            x = (r.get("duration") or 0) / 3600
        else:
            x = 1
        W[w] = W.get(w, 0) + x
    return [[k, v] for k, v in sorted(W.items())]


def por_tipo_act(R0):
    """Tiempo por tipo, de más a menos, con su porcentaje."""
    C = {}
    for r in R0:
        C[r["type"]] = C.get(r["type"], 0) + (r.get("duration") or 0)
    ce = sorted(C.items(), key=lambda kv: -kv[1])
    tot = sum(v for _, v in ce) or 1
    return [{"tipo": t, "seg": v, "pct": v / tot * 100} for t, v in ce]


def calendario_act(R0, D, dias, hoy):
    """Minutos de actividad por día y el primer lunes que se pinta (ISO)."""
    mp = {}
    for r in R0:
        k = r["startTimeLocal"][:10]
        mp[k] = mp.get(k, 0) + (r.get("duration") or 0) / 60
    todos = sorted(r["startTimeLocal"][:10] for r in D)
    inicio = corte_periodo(dias, hoy) if dias else todos[0]
    return {"desde": _lunes(inicio), "minutos": mp}


def opacidad_cal(m):
    """Intensidad del color de un día del calendario según sus minutos (0 = descanso)."""
    return min(1, 0.25 + m / 90 * 0.75) if m else 0


def ordenar_actividades(L, orden):
    """Orden de la lista: más recientes, mayor distancia, mayor duración o más calorías."""
    claves = {
        "date": lambda r: r["startTimeLocal"],
        "dist": lambda r: r.get("distance") or 0,
        "dur": lambda r: r.get("duration") or 0,
        "cal": lambda r: r.get("calories") or 0,
    }
    return sorted(L, key=claves[orden], reverse=True)


def buscar_actividades(L, q, nombre_tipo):
    """Búsqueda por nombre, tipo o lugar («nombre_tipo» da el nombre en español del tipo)."""
    q = q.lower()
    if not q:
        return L
    return [r for r in L if ((r.get("activityName") or "") + nombre_tipo(r["type"]) + (r.get("locationName") or "")).lower().find(q) >= 0]


def kpis_actividad(r):
    """Datos de la cabecera del detalle, en orden y solo los que se enseñan: [clave, valor]."""
    run = run_js(r["type"])
    cand = [
        ("dist", _gt(r.get("distance"), 0), r.get("distance")),
        ("tiempo", True, r.get("duration")),
        ("ritmo", run, r.get("averageSpeed")),
        ("fc", bool(r.get("averageHR")), [r.get("averageHR"), r.get("maxHR")]),
        ("kcal", bool(_redondeo_js(r.get("calories") or 0)), r.get("calories")),
        ("desnivel", _gt(r.get("elevationGain"), 0), r.get("elevationGain")),
        ("efecto", bool(r.get("aerobicTrainingEffect")), r.get("aerobicTrainingEffect")),
        ("carga", bool(_redondeo_js(r.get("activityTrainingLoad") or 0)), r.get("activityTrainingLoad")),
        ("vo2", bool(r.get("vO2MaxValue")), r.get("vO2MaxValue")),
        ("zancada", _gt(r.get("avgStrideLength"), 0), r.get("avgStrideLength")),
        ("contacto", _gt(r.get("avgGroundContactTime"), 0), r.get("avgGroundContactTime")),
        ("oscilacion", _gt(r.get("avgVerticalOscillation"), 0), r.get("avgVerticalOscillation")),
        ("relacion", _gt(r.get("avgVerticalRatio"), 0), r.get("avgVerticalRatio")),
    ]
    return [[k, v] for k, cond, v in cand if cond]


def ritmo_detalle(sp):
    """Serie de ritmo del detalle: sin los puntos de casi parado (< 0,8 m/s)."""
    return [v if v is not None and v > 0.8 else None for v in sp]
