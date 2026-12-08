"""Cálculos del peso (spec 0089, T015d). Traslado de la parte numérica de coach.py; el texto se queda allí.

Series: plan["weight"]["series"], lista de {fecha, kg} de la más antigua a la más nueva.
Solo stdlib: no importa frontend, SQL, Garmin ni HTTP.
"""
from datetime import timedelta

from app.domain.calculations.plan import fecha_de

UMBRAL_CAMBIO_KG = 0.2   # por debajo, el cambio no se menciona
DIAS_REFERENCIA = 21     # la comparación es con la medición de hace 21 días o más


def limite_de_peso(meta_kg):
    """El peso a partir del cual aún no se ha llegado a la meta: el entero superior de la meta."""
    return -int(-meta_kg // 1)


def cambio_de_peso(series):
    """None si no hay mediciones. Si no, el peso actual, la medición de referencia (la última de hace 21 días o
    más), los días entre ambas y el cambio en kg (None si no llega a 0,2 kg o no hay referencia)."""
    if not series:
        return None
    actual = series[-1]["kg"]
    fecha_actual = fecha_de(series[-1]["fecha"])
    anterior = next((x for x in reversed(series)
                     if fecha_de(x["fecha"]) <= fecha_actual - timedelta(days=DIAS_REFERENCIA)), None)
    cambio = None
    dias = None
    if anterior and abs(anterior["kg"] - actual) >= UMBRAL_CAMBIO_KG:
        cambio = anterior["kg"] - actual
        dias = (fecha_actual - fecha_de(anterior["fecha"])).days
    return {"actual": actual, "anterior": anterior, "cambio": cambio, "dias": dias}
