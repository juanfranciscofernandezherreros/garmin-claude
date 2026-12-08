"""Sincronización (spec 0089, T028): no admite ningún dato de entrada y devuelve solo recuentos y estado."""
from app.schemas.common import Entrada, Salida


class SyncPeticion(Entrada):
    """Vacía a propósito: ni fechas, ni tokens, ni borrados. Cualquier campo da 422."""


class SyncResponse(Salida):
    estado: str
    resumen: str
