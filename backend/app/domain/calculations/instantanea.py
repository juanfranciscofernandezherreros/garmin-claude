"""Cifras derivadas de las vistas (spec 0089, T037): lo que antes calculaba la app nativa y hoy pinta React.

Todo sale de la propia proyección (`proyeccion_vistas`), sin una segunda implementación. Puro: no lee ni escribe nada.
"""
from datetime import date, timedelta

from app.domain.calculations.plan_diario import _redondeo_js


def _lunes(d):
    return d - timedelta(days=d.weekday())


def _tarjetas(agenda, con_sesiones=()):
    """El día que enseña la tarjeta Hoy en cada fecha: el siguiente si lo de ese día está hecho y está en el plan.

    con_sesiones: fechas con sesiones publicadas, que también cuentan como «en el plan» (spec 0099)."""
    fechas = {d["fecha"] for d in agenda} | set(con_sesiones)
    salida = []
    for d in agenda:
        siguiente = (date.fromisoformat(d["fecha"]) + timedelta(days=1)).isoformat()
        salida.append({**d, "tarjeta": siguiente if d.get("hecho") and siguiente in fechas else d["fecha"]})
    return salida


def _km_semanas(datos):
    """Km de carrera previstos y hechos de cada semana del calendario del plan, por su lunes.

    Previstos: el total semanal del plan; fuera de sus semanas, la suma de los días (spec 0045)."""
    plan = {s["lunes"]: s.get("km") or 0 for s in datos.get("semanas") or []}
    lunes = set(plan)
    pestana = datos.get("planPestana") or {}
    if pestana.get("mesDesde") and pestana.get("mesHasta"):
        dia = _lunes(date.fromisoformat(pestana["mesDesde"] + "-01"))
        while dia.isoformat()[:7] <= pestana["mesHasta"]:
            lunes.add(dia.isoformat())
            dia += timedelta(days=7)

    km_dia = {d["fecha"]: d.get("km") or 0 for d in datos.get("agenda") or []}
    hechos = {}
    for r in (datos.get("actividad") or {}).get("lista") or []:
        if r.get("carrera"):
            semana = _lunes(date.fromisoformat(r["inicio"][:10])).isoformat()
            hechos[semana] = hechos.get(semana, 0) + (r.get("distancia") or 0) / 1000

    lunes |= set(hechos)  # semanas corridas fuera del plan

    def previstos(w):
        if w in plan:
            return plan[w]
        inicio = date.fromisoformat(w)
        return sum(km_dia.get((inicio + timedelta(days=i)).isoformat(), 0) for i in range(7))

    return {w: {"plan": previstos(w), "hecho": hechos.get(w, 0)} for w in sorted(lunes)}


def _pct(parte, total):
    return _redondeo_js(parte / total * 100) if total else None


def _detalle(detalle):
    zonas = detalle.get("zonas") or []
    total = sum(z[1] for z in zonas)
    return {**detalle, "zonasPct": [_pct(z[1], total if total > 0 else 1) for z in zonas]}


def completar(datos):
    """La instantánea con sus cifras derivadas. No modifica la que recibe."""
    dias = (datos.get("planPestana") or {}).get("diasPorFecha") or {}
    publicadas = [f for f, d in dias.items() if any(s["origen"] == "publicacion" for s in d["sesiones"])]
    salida = {**datos, "agenda": _tarjetas(datos.get("agenda") or [], publicadas), "kmSemanas": _km_semanas(datos)}
    forma = datos.get("forma")
    if forma:
        salida["forma"] = {**forma, "pasos30": [{**r, "pct": _pct(r.get("pasos") or 0, r.get("objetivo"))}
                                                for r in forma.get("pasos30") or []]}
    actividad = datos.get("actividad")
    if actividad:
        salida["actividad"] = {**actividad, "detalle": {k: _detalle(v) for k, v in
                                                        (actividad.get("detalle") or {}).items()}}
    return salida
