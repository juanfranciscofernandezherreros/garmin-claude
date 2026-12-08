"""Cálculos de las actividades para el entrenador (spec 0089, T015d). Traslado literal de coach.py.

Solo números y ventanas de fechas: los textos siguen en coach.py. Solo stdlib.
"""
from datetime import timedelta

from app.domain.calculations.plan import fecha_de

RUN_TYPES = ("running", "track_running", "trail_running", "treadmill_running", "street_running")
STRENGTH_TYPES = ("strength_training", "hiit", "pilates", "yoga", "indoor_cardio")


def es_carrera(tipo):
    """Si el tipo de actividad es una carrera a pie (incluye cualquier «running»)."""
    return tipo in RUN_TYPES or "running" in tipo


def dentro_de(lista, hoy, dias):
    """Las actividades de los últimos «dias» días, hoy incluido."""
    a = hoy - timedelta(days=dias - 1)
    return [r for r in lista if a <= fecha_de(r["startTimeLocal"]) <= hoy]


def km_desde(actividades, desde):
    """Kilómetros de las actividades desde una fecha (incluida)."""
    return sum(r["distance"] for r in actividades if fecha_de(r["startTimeLocal"]) >= desde) / 1000


def km_entre(actividades, desde, hasta):
    """Kilómetros de las actividades con fecha en [desde, hasta)."""
    return sum(r["distance"] for r in actividades if desde <= fecha_de(r["startTimeLocal"]) < hasta) / 1000


def zonas_en_ventana(actividades, detalles):
    """Segundos por zona de FC (1 a 5) y su total, sumando las zonas de cada actividad con detalle."""
    zs, ztot = [0] * 5, 0
    for r in actividades:
        for z in (detalles.get(r["activityId"]) or {}).get("zones") or []:
            if 1 <= z[0] <= 5:
                zs[z[0] - 1] += z[1]
                ztot += z[1]
    return zs, ztot


def serie_volumen(actividades, inicio_semana, km_plan):
    """12 semanas: 8 reales (hasta la actual) y 4 del plan, como [lunes, km reales, km del plan]."""
    vol = []
    for i in range(-7, 5):
        m = inicio_semana + timedelta(days=7 * i)
        real = km_entre(actividades, m, m + timedelta(days=7)) if i <= 0 else None
        vol.append([m.isoformat(), None if real is None else round(real, 1), km_plan.get(m.isoformat())])
    return vol
