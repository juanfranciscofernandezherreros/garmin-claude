"""Conexión con Garmin Connect con los tokens guardados (spec 0089, T025)."""
from app.integrations import garmin_auth


def conectar(tokens=None):
    """Un cliente con la sesión iniciada. `garminconnect` solo se importa al usarlo."""
    from garminconnect import Garmin
    api = Garmin()
    api.login(str(tokens or garmin_auth.ruta_tokens()))
    return api
