"""Cálculos de recuperación y forma (spec 0089, T015c). Traslado literal de coach.py: los textos se quedan allí.

Entradas: H son los registros de salud (plan["health"]) ya filtrados hasta hoy; hoy es la fecha de referencia.
Solo stdlib: no importa frontend, SQL, Garmin ni HTTP.
"""
from datetime import timedelta

from app.domain.calculations.plan import fecha_de
from app.domain.calculations.util import media


def sueno_recientes(h14):
    """Sueño de los últimos 14 días: horas con dato, media, noches cortas (<6 h), puntuación media y noches sin dato."""
    sl = [h["sueno_h"] for h in h14 if h["sueno_h"]]
    return {
        "horas": sl,
        "media": sum(sl) / len(sl) if sl else None,
        "cortas": len([x for x in sl if x < 6]) if sl else 0,
        "puntos": media([h["sueno_pts"] for h in h14]),
        "sin_datos": len([h for h in h14 if not h["sueno_h"]]),
    }


def vfc_reciente(h):
    """El último registro con estado de VFC; None si no hay ninguno."""
    return next((x for x in reversed(h) if x["vfc_estado"]), None)


def pulso_reposo(h):
    """(media de los últimos 7 días, media de los 28 anteriores) de la FC en reposo."""
    return media([x["fc_reposo"] for x in h[-7:]]), media([x["fc_reposo"] for x in h[-35:-7]])


def tendencia_vo2(vo2, hoy):
    """Cambio del VO2 máx. frente a hace 8 semanas. None si hay menos de dos mediciones."""
    if len(vo2) < 2:
        return None
    ref = next((v for v in reversed(vo2) if fecha_de(v["fecha"]) <= hoy - timedelta(days=56)), vo2[0])
    return {"diferencia": vo2[-1]["valor"] - ref["valor"], "ref": ref}


def prediccion_media(pred, hoy):
    """Última predicción de media maratón y su cambio frente a la de hace 90 días. None si no hay ninguna con media."""
    p = [x for x in pred if x["media"]]
    if not p:
        return None
    ref = next((x for x in reversed(p) if fecha_de(x["fecha"]) <= hoy - timedelta(days=90)), p[0])
    return {"media": p[-1]["media"], "diferencia": ref["media"] - p[-1]["media"]}
