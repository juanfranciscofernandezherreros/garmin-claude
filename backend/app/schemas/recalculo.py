"""Recalcular (spec 0103)."""
from typing import Literal, Optional

from app.schemas.common import Salida


class CambioDia(Salida):
    fecha: str
    antes: str
    despues: str
    km_antes: float
    km_despues: float


class Recalculo(Salida):
    estado: Literal["sin_cambios", "propuesta", "parar"]
    motivo: str
    cumplimiento: Optional[int]
    semaforo: Literal["verde", "amarillo", "rojo"]
    cambios: list[CambioDia]
    garmin_fallos: int
