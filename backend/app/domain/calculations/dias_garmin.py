"""Los días en descanso que tienen sesiones de Garmin pasan a ser días de entrenamiento (spec 0100).

Se aplica una vez al plan, antes de calcular nada: comida, semana, cumplimiento y resumen salen de lo mismo. No escribe
en la base. Los kilómetros son una estimación cuando la sesión va por tiempo.
"""
import re
from datetime import date, timedelta

from app.domain.calculations.plan_diario import dia_plan

MIN_POR_KM = 7.5  # ritmo de rodaje del plan, para estimar los kilómetros de lo que va por tiempo
_CALIDAD = re.compile(r"serie|pista|test|vam|fartlek|tempo|umbral|cuesta|\d\s*[x×]\s*\d", re.IGNORECASE)
_LARGA = re.compile(r"tirada|larga", re.IGNORECASE)
_PASOS = {"warmup": "Calentamiento", "interval": "Intervalo", "recovery": "Recuperación", "cooldown": "Vuelta a la calma"}
_ORDEN = {"q": 3, "l": 2, "e": 1, "gym": 0}


def _totales(pasos):
    """(metros, segundos) de los pasos, contando las repeticiones."""
    metros = segundos = 0
    for p in pasos:
        if p.get("tipo") == "repeat":
            m, s = _totales(p.get("pasos") or [])
            metros += m * p.get("repeticiones", 1)
            segundos += s * p.get("repeticiones", 1)
        elif p.get("fin") == "distance":
            metros += p.get("valor") or 0
        elif p.get("fin") == "time":
            segundos += p.get("valor") or 0
    return metros, segundos


def _km(sesion):
    metros, segundos = _totales(sesion.get("pasos") or [])
    if metros or segundos:
        return round(metros / 1000 + segundos / 60 / MIN_POR_KM, 1)
    nombre = sesion.get("nombre") or ""
    km = re.search(r"(\d+(?:[.,]\d+)?)\s*km", nombre, re.IGNORECASE)
    if km:
        return float(km.group(1).replace(",", "."))
    minutos = re.search(r"(\d+)\s*(?:min|')", nombre, re.IGNORECASE)
    if minutos:
        return round(int(minutos.group(1)) / MIN_POR_KM, 1)
    series = re.search(r"(\d+)\s*[x×]\s*(\d{3,4})", nombre)
    return round(int(series.group(1)) * int(series.group(2)) / 1000, 1) if series else 0


def _tipo(sesion):
    nombre = sesion.get("nombre") or ""
    if sesion.get("deporte", "carrera") != "carrera":
        return "gym"
    pasos = sesion.get("pasos") or []
    if _CALIDAD.search(nombre) or any(p.get("tipo") == "repeat" for p in pasos):
        return "q"
    if _LARGA.search(nombre) or _km(sesion) * MIN_POR_KM >= 60:
        return "l"
    return "e"


def _texto(p):
    if p.get("tipo") == "repeat":
        return [f"{p.get('repeticiones')} veces", ", ".join(" ".join(_texto(x)) for x in p.get("pasos") or [])]
    valor = p.get("valor")
    cantidad = ("hasta pulsar vuelta" if valor is None else f"{valor / 1000:g} km" if p.get("fin") == "distance"
                else f"{valor / 60:g} min")
    ritmo = p.get("ritmo")
    if ritmo:
        rapido, lento = (f"{int(v) // 60}:{int(v) % 60:02d}" for v in (ritmo["rapido"], ritmo["lento"]))
        cantidad += f" a {rapido}–{lento} /km"
    return [_PASOS.get(p.get("tipo"), "Paso"), cantidad]


def con_sesiones(pl, sesiones):
    """Devuelve el plan con esos días rellenos y el total y la larga de sus semanas puestos al día."""
    por_fecha = {}
    for s in sesiones or []:
        if s.get("estado") == "programado":
            por_fecha.setdefault(s["fecha"], []).append(s)
    if not por_fecha:
        return pl
    M = dia_plan(pl["weeks"], pl["races"], pl.get("dias"))
    nuevos = {}
    for fecha, lista in por_fecha.items():
        base = M.get(fecha)
        if not base or base.get("t") != "rest":
            continue
        tipo = max((_tipo(s) for s in lista), key=_ORDEN.get)
        # el mayor, no la suma: dos sesiones el mismo día suelen ser la misma subida dos veces
        nuevos[fecha] = {"t": tipo, "label": " + ".join(s.get("nombre") or "Sesión" for s in lista),
                         "km": max(_km(s) if s.get("deporte", "carrera") == "carrera" else 0 for s in lista),
                         "st": [_texto(p) for p in (max(lista, key=_km).get("pasos") or [])],
                         "w": base.get("w"), "garmin": True}
    if not nuevos:
        return pl
    dias, semanas = dict(pl.get("dias") or {}), []
    for w in pl["weeks"]:
        lunes = date.fromisoformat(w["lunes"])
        fechas = [(lunes + timedelta(days=i)).isoformat() for i in range(7)]
        if any(f in nuevos for f in fechas):
            for f in fechas:  # se fijan los siete: cambiar los km de la semana no debe mover los demás días
                dias[f] = nuevos.get(f) or M[f]
            km = round(sum(dias[f].get("km") or 0 for f in fechas), 1)
            larga = max([0] + [dias[f].get("km") or 0 for f in fechas if dias[f].get("t") == "l"])
            w = {**w, "km": km, "larga": larga}
        semanas.append(w)
    return {**pl, "weeks": semanas, "dias": dias}
