"""Comprobación de la clave personal de Garmin (spec 0107). Sin datos de entrada; la respuesta no lleva valores."""
from typing import Any, Optional

from app.schemas.common import Entrada, Salida


class ComprobacionPeticion(Entrada):
    """Vacía a propósito."""


class ComprobacionResponse(Salida):
    conecta: bool
    mensaje: str
    actividades: Optional[int] = None
    caduca: Optional[str] = None
    dias: Optional[int] = None
    enlace: str
    formas: dict[str, Any]
