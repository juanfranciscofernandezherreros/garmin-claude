"""Tarjeta de Hoy, semanas, fases y cumplimiento (spec 0089, T015). Traslado de ui/plan.js, sin cambios de
lógica ni de textos. Solo stdlib. Equivalencia probada con casos_plan_resto.json.

pl es el plan interno (weeks, races, detail, dias, textos); d, las actividades.
"""
import re
from datetime import date, timedelta

from app.domain.calculations.actividad import run_js
from app.domain.calculations.formato_es import MESES, fT
from app.domain.calculations.plan_diario import _redondeo_js, dia_plan
from app.domain.calculations.tipos_actividad import ti

DIAS = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
_CLUB = re.compile(r"\bclub\b", re.IGNORECASE | re.ASCII)


def mas_dias(fecha, n):
    return (date.fromisoformat(fecha) + timedelta(days=n)).isoformat()


def fin_semana(lunes):
    return mas_dias(lunes, 6)


def lunes_de(fecha):
    """wkOf: el lunes de la semana de una fecha."""
    d = date.fromisoformat(fecha[:10])
    return (d - timedelta(days=d.weekday())).isoformat()


# ---------- primera tarjeta de Hoy (spec 0043) ----------

def sesion_hecha(p, actividades):
    """Carrera a pie: hace falta una carrera; resto: una actividad que no lo sea. Descanso y libre, nunca."""
    if not p or p.get("t") in ("rest", "x"):
        return False
    correr = p.get("t") in ("q", "e", "l", "r")
    return any(run_js(r.get("type")) == correr for r in actividades)


def deporte_de(p):
    """Deporte de una sesión base: «descanso» si no cuenta como entrenamiento (descanso y libre)."""
    if not p or p.get("t") in ("rest", "x"):
        return "descanso"
    return "carrera" if p.get("t") in ("q", "e", "l", "r") else "otro"


def correspondencias(sesiones, actividades, fecha, hoy):
    """Qué sesión de un día se puede dar por hecha (spec 0099, FR-011). sesiones: [{"id", "deporte"}].

    Devuelve ({id: (cumplimiento, actividadId)}, hechas, previstas). Una sesión solo se da por hecha con una pareja
    inequívoca en los dos sentidos: una sesión y una actividad de su deporte. Si hay varias de cualquiera de los dos
    lados queda sin asignar, aunque el recuento del día sí las cuente. Una actividad nunca cuenta para dos sesiones."""
    salida = {s["id"]: ("no_cuenta", None) for s in sesiones}
    hechas = previstas = 0
    for correr in (True, False):
        grupo = [s for s in sesiones if s["deporte"] == ("carrera" if correr else "otro")]
        if not grupo:
            continue
        suyas = [r for r in actividades if run_js(r.get("type")) == correr]
        previstas += len(grupo)
        hechas += min(len(grupo), len(suyas))
        for s in grupo:
            if not suyas:
                salida[s["id"]] = ("pendiente" if fecha >= hoy else "no_hecho", None)
            elif len(grupo) == 1 and len(suyas) == 1:
                salida[s["id"]] = ("hecho", suyas[0].get("activityId"))
            else:
                salida[s["id"]] = ("sin_asignar", None)
    return salida, hechas, previstas


def sesiones_del_dia(fecha, p, publicadas):
    """Las sesiones que cuentan o dan contexto un día, con la identidad que usa la web."""
    base = [{"id": "base-" + fecha, "deporte": deporte_de(p)}] if p and not p.get("garmin") else []
    return base + [{"id": s["id"], "deporte": s.get("deporte", "carrera")} for s in publicadas]


def hechas_del_dia(d, fecha):
    return sorted((r for r in d if r["startTimeLocal"][:10] == fecha), key=lambda r: r["startTimeLocal"])


def texto_hecha(r):
    return f"{r.get('activityName') or ti(r['type'])[0]} · {fT(r.get('duration') or 0)}"


def tarjeta_hoy(d, hoy, dias_plan):
    """Qué día enseña la tarjeta: hoy, o mañana si lo de hoy está hecho y mañana está en el plan."""
    siguiente = mas_dias(hoy, 1)
    hecho = bool(dias_plan.get(siguiente)) and sesion_hecha(dias_plan.get(hoy), hechas_del_dia(d, hoy))
    return {"fecha": siguiente if hecho else hoy, "hecho": hecho}


# ---------- bloques, fases y pestaña Plan ----------

def dia_mes(fecha):
    f = date.fromisoformat(fecha)
    return f"{f.day} {MESES[f.month - 1]}"


def bloque_de(pl, fecha):
    """macro: nombre del bloque de una fecha; '' si ninguno."""
    bloques = pl["textos"].get("bloques") or []
    return next((b["nombre"] for b in bloques if b["desde"] <= fecha <= b["hasta"]), "")


def subtitulo_fase(pl, fecha, semana):
    bloque = bloque_de(pl, fecha)
    partes = ["fase " + semana["fase"] if semana and semana.get("fase") else "",
              "bloque " + bloque if bloque else ""]
    return " · ".join(p for p in partes if p)


def etiqueta_semana(semana):
    return " · semana de carrera" if semana.get("carrera") else ""


def textos_plan(pl):
    """Fases, objetivo, semana tipo y meses del calendario, como los muestra la pestaña Plan."""
    tx = pl["textos"]
    return {"fases": [[dia_mes(b["desde"]) + " – " + dia_mes(b["hasta"]), b["nombre"], b.get("texto")]
                      for b in tx.get("bloques") or []],
            "objetivo": tx["objetivo"]["texto"],
            "semanaTipo": tx["semana_tipo"] + " Pulsa cualquier día del calendario para ver qué hacer y qué comer.",
            "meses": [pl["weeks"][0]["lunes"][:7], fin_semana(pl["weeks"][-1]["lunes"])[:7]]}


def km_plan_semana(pl, lunes, dias_plan):
    """El total semanal del plan; solo fuera de sus semanas se suman los días."""
    w = next((x for x in pl["weeks"] if x["lunes"] == lunes), None)
    if w:
        return w["km"]
    return sum((dias_plan.get(mas_dias(lunes, i)) or {}).get("km") or 0 for i in range(7))


def semana_actual(pl, hoy):
    """Semana del plan que contiene hoy. None fuera del plan."""
    cw = next((w for w in pl["weeks"] if w["lunes"] <= hoy < mas_dias(w["lunes"], 7)), None)
    if not cw:
        return None
    m = dia_plan(pl["weeks"], pl["races"], pl.get("dias"))
    dias = []
    for i in range(7):
        p = m[mas_dias(cw["lunes"], i)]
        dias.append({"d": DIAS[i], "label": p["label"].replace(" 🔒", "", 1), "km": p.get("km") or 0})
    return {"n": cw["n"], "fase": cw["fase"], "bloque": bloque_de(pl, hoy), "km": cw["km"], "dias": dias}


def es_club(p):
    return bool(p) and bool(_CLUB.search(p.get("label") or ""))


def carreras_por_dia(d):
    salida = {}
    for r in d:
        if run_js(r.get("type")):
            salida.setdefault(r["startTimeLocal"][:10], []).append(r)
    return salida


def km_a_km(p):
    """La tabla km a km solo la lleva la carrera de Zara."""
    return p.get("t") == "r" and "Zara" in p.get("label", "")


# ---------- cumplimiento semanal ----------

def cumplimiento(pl, d, hoy, publicadas=None):
    """Km previstos frente a hechos, sesión clave, larga, carrera y días con entreno, de la semana más reciente.

    publicadas: {fecha: [sesiones programadas]} (spec 0099). Con ello se añade el recuento de sesiones, aparte del de
    días; los kilómetros y los objetivos no cambian."""
    m = dia_plan(pl["weeks"], pl["races"], pl.get("dias"))
    por_dia, km_semana = {}, {}
    for r in d:
        por_dia.setdefault(r["startTimeLocal"][:10], []).append(r)
    for r in d:
        if run_js(r.get("type")):
            w = lunes_de(r["startTimeLocal"])
            km_semana[w] = km_semana.get(w, 0) + (r.get("distance") or 0) / 1000
    salida = []
    for w in reversed([w for w in pl["weeks"] if w["lunes"] <= hoy]):
        ds = [mas_dias(w["lunes"], i) for i in range(7)]
        previstos, hechos, clave, larga, carrera = 0, 0, None, None, None
        sesiones = sesiones_hechas = 0
        for k in ds:
            p = m.get(k)
            if not p:
                continue
            actividades = por_dia.get(k, [])
            runs = [r for r in actividades if run_js(r.get("type"))]
            pasado = k < hoy or bool(actividades)
            if not pasado:
                continue
            extra = (publicadas or {}).get(k) or []
            _, n_hechas, n_previstas = correspondencias(sesiones_del_dia(k, p, extra), actividades, k, hoy)
            sesiones += n_previstas
            sesiones_hechas += n_hechas
            if extra:
                previstos += 1
                hechos += 1 if n_hechas else 0
            elif p.get("t") not in ("rest", "x"):
                previstos += 1
                hechos += 1 if actividades else 0
            if p.get("t") == "q":
                clave = bool(runs)
            if p.get("t") == "l":
                mx = max([0] + [(r.get("distance") or 0) / 1000 for r in runs])
                km = p.get("km") or 0
                larga = {"estado": "ok" if mx >= km * .85 else "warn" if mx else "ko", "mx": mx, "km": p.get("km")}
            if p.get("t") == "r":
                mejor = max(runs, key=lambda r: r.get("distance") or 0, default=None)
                carrera = {"ok": True, "dur": mejor.get("duration")} if mejor else {"ok": False, "dur": 0}
        ak = km_semana.get(w["lunes"]) or 0
        pct = _redondeo_js(ak / w["km"] * 100) if w["km"] else 0
        salida.append({"n": w["n"], "lunes": w["lunes"], "fase": w["fase"], "live": ds[6] >= hoy, "ak": ak,
                       "pk": w["km"], "pct": pct, "col": "ok" if pct >= 90 else "warn" if pct >= 70 else "bad",
                       "q": clave, "l": larga, "rc": carrera, "plan": previstos, "done": hechos,
                       **({} if publicadas is None else {"sesiones": sesiones, "sesionesHechas": sesiones_hechas})})
    return salida
