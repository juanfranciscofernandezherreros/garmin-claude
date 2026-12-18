"""Comprobar la clave personal de Garmin desde el panel (spec 0107, T003 en la nube): solo la cuenta propietaria.

Pide un token, lee las actividades de 7 días y mide la forma (nombres y tipos de campos, nunca valores) de cada
endpoint que usará la sincronización. No escribe en la base ni en Garmin. Los errores son mensajes fijos.
"""
from datetime import date, timedelta

from app.domain.identidad import exigir_propietario
from app.integrations import garmin_personal as gp


def comprobar(hoy=None, cliente=None):
    exigir_propietario()
    hoy = hoy or date.today()
    caduca = gp.caducidad_configurada()
    base = {"enlace": gp.ENLACE_CLAVE, "caduca": caduca.isoformat() if caduca else None,
            "dias": (caduca - hoy).days if caduca else None}
    try:
        c = cliente or gp.ClientePersonal(gp.clave_configurada())
        desde, ayer = (hoy - timedelta(days=7)).isoformat(), (hoy - timedelta(days=1)).isoformat()
        lista = c.actividades(desde, hoy.isoformat()) or []
    except gp.ErrorPersonal as e:
        return {**base, "conecta": False, "mensaje": str(e), "actividades": None, "formas": {}}
    ident = lista[0].get("activityId") if lista and isinstance(lista[0], dict) else None
    formas = {}
    for nombre, pedir in gp.MUESTRAS.items():
        try:
            formas[nombre] = {"forma": gp.forma(pedir(c, ayer, desde, hoy.isoformat(), ident))}
        except gp.ErrorPersonal as e:
            formas[nombre] = {"error": type(e).__name__, "codigo": getattr(e, "codigo", None)}
    return {**base, "conecta": True, "mensaje": f"Conexión correcta: {len(lista)} actividades en 7 días.",
            "actividades": len(lista), "formas": formas}
