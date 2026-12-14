"""Sincronizar el plan con Garmin (spec 0100): sin datos de entrada y solo recuentos de salida."""
from app.schemas.common import Entrada, Salida


class SincronizarPlan(Entrada):
    """Vacía a propósito: cualquier campo da 422."""


class PlanSincronizado(Salida):
    sesiones: int
    creadas: int
    actualizadas: int
    borradas: int
    sinGuardar: int
