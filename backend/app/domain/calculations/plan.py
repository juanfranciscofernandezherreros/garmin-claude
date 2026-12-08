"""Cálculos del plan y de las carreras (spec 0089, T015b). Única implementación: coach.py los importa de aquí.

Traslado literal de coach.py (sin cambios de lógica); la equivalencia está probada con casos_plan.json,
capturados del código anterior. Solo stdlib: no importa frontend, SQL, Garmin ni HTTP.
"""
from datetime import date, timedelta

PREFIJOS = ("Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom")


def fecha_de(s):
    """Fecha AAAA-MM-DD de un texto ISO (con o sin hora)."""
    return date.fromisoformat(s[:10])


def km_de_carrera(etiqueta):
    """Kilómetros de una etiqueta de carrera («10K», «21,1», «42,195»); None si no se entiende."""
    try:
        return float(etiqueta.upper().replace("K", "").replace(",", "."))
    except ValueError:
        return None


def dia_de_tirada_larga(semana, plan):
    """El día de la tirada larga de una semana: el que marque «dias» como larga («t»: «l») o, si no hay, el sábado."""
    lunes = fecha_de(semana["lunes"])
    for i in range(7):
        d = lunes + timedelta(days=i)
        if (plan.get("dias") or {}).get(d.isoformat(), {}).get("t") == "l":
            return d
    return lunes + timedelta(days=5)


def sesion_clave(semana, plan):
    """(día de la semana 0–6 o None, texto) de la sesión clave: el día es el que tiene en el calendario (spec 0063)."""
    texto = semana["clave"]
    prefijo = next((i for i, p in enumerate(PREFIJOS) if texto.startswith(p + ": ")), None)
    if prefijo is not None:
        texto = texto[len(PREFIJOS[prefijo]) + 2:]
    lunes = fecha_de(semana["lunes"])
    calidad = [i for i in range(7)
               if (plan.get("dias") or {}).get((lunes + timedelta(days=i)).isoformat(), {}).get("t") == "q"]
    if calidad:
        return (prefijo if prefijo in calidad else calidad[0]), texto
    return prefijo, texto
