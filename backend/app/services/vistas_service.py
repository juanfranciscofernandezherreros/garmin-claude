"""Vistas calculadas de la web (spec 0089, T057): la página solo pinta. No lee nada: recibe (D, X, PL).

Las vistas son la proyección de `proyeccion_vistas` más lo que solo tiene la web: Peso, Artículos y los avisos de
coherencia. No hay cálculos propios: solo se componen los del dominio.
"""
import json

from app.domain.calculations import articulos as ar
from app.domain.calculations import bascula, comparar
from app.domain.calculations.coherencia import coherencia
from app.domain.calculations.plan_diario import dia_plan
from app.domain.errors import NoExiste
from app.services import proyeccion_vistas

VERSION = proyeccion_vistas.VERSION


def componer(D, X, PL, momento, sesiones=None):
    """{version, generated_at, today, views}. momento: la hora del ordenador; sesiones: las publicadas (spec 0099)."""
    hoy = momento.date().isoformat()
    D, X, pl = json.loads(json.dumps([D, X or {}, PL], ensure_ascii=False))
    views = proyeccion_vistas.proyectar(D, X, pl, momento.strftime("%Y-%m-%dT%H:%M"), hoy, normalizado=True,
                                       sesiones=sesiones)
    lista = pl["textos"].get("articulos") or []
    M = dia_plan(pl["weeks"], pl["races"], pl.get("dias"))
    views["peso"] = bascula.datos_bascula(pl.get("bascula"), hoy)
    views["articulos"] = [ar.articulo_vista(lista, a["id"], M) for a in ar.articulos(lista)]
    views["coherencia"] = coherencia(pl, hoy)
    return {"version": proyeccion_vistas.VERSION, "generated_at": momento.isoformat(timespec="seconds"),
            "today": hoy, "views": views}


def parciales(hoy, datos=None):
    """Spec 0106 (P6): (vistas que no dependen del plan, filas de actividades), de la base del usuario activo."""
    from app.domain.calculations import datos_garmin as dg
    from app.repositories import garmin_data
    bd = (datos or garmin_data).leer_todo()
    filas = dg.filas_actividades(bd["actividades"])
    return proyeccion_vistas.parciales(filas, dg.detalles_actividades(filas, bd["detalles"]), bd.get("bascula") or [],
                                       hoy), filas


def para_pagina(views):
    """Las vistas que se incrustan en la página: sin lo que ella ya lleva en sus datos (lista y series)."""
    actividad = views["actividad"]
    detalle = {k: {"kpis": d["kpis"], "zonasPct": d["zonasPct"], "sp": (d.get("s") or {}).get("sp")}
               for k, d in actividad["detalle"].items()}
    return {**views, "actividad": {"periodos": actividad["periodos"], "detalle": detalle}}


def _texto_fila(f):
    """Los textos de una fila ya formateados, como los pinta la web (spec 0081)."""
    return {"ref": comparar.fmt_valor(f["clave"], f["ref"]), "nueva": comparar.fmt_valor(f["clave"], f["nueva"]),
            "dif": comparar.fmt_dif(f["clave"], f["dif"]), "pct": comparar.fmt_pct(f["pct"])}


def comparacion(D, a, b):
    """La comparación de las actividades a y b (sus identificadores), con su resumen y el texto para copiar."""
    por_id = {str(r["activityId"]): r for r in D}  # según el origen, el identificador llega como número o texto
    a, b = str(a), str(b)
    if a not in por_id or b not in por_id:
        raise NoExiste("Esa actividad no existe.")
    c = comparar.comparar_actividades(por_id[a], por_id[b])
    filas = [{**f, "texto": _texto_fila(f)} for f in c.get("filas", [])]
    return {**c, "filas": filas, "avisos": c.get("avisos", []), "resumen": comparar.resumen_comparacion(c),
            "texto": comparar.texto_para_claude(c)}
