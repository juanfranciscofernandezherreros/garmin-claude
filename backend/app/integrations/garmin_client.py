"""Conexión con Garmin Connect con los tokens guardados (spec 0089, T025)."""
from app.integrations import garmin_auth


def conectar(tokens=None):
    """Un cliente con la sesión iniciada. `garminconnect` solo se importa al usarlo."""
    from garminconnect import Garmin
    api = Garmin()
    api.login(str(tokens or garmin_auth.ruta_tokens()))
    return api


def conectar_con_clave(email, clave):
    """(cliente, pide_verificacion) con usuario y contraseña, sin guardar tokens (spec 0103, D5).

    Sin tokenstore ni GARMINTOKENS la librería no escribe nada; con return_on_mfa no pide el código: si Garmin lo
    exige, devuelve pide_verificacion=True y la sesión queda sin abrir."""
    from garminconnect import Garmin
    api = Garmin(email, clave, return_on_mfa=True)
    estado, _ = api.login(None)
    return api, estado == "needs_mfa"
