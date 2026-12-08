"""Pesajes (spec 0091). Las fechas van en la ruta."""
from pydantic import StrictFloat, StrictInt

from app.schemas.common import Entrada, Salida


class PesoNuevo(Entrada):
    kg: StrictFloat | StrictInt


class Peso(Salida):
    fecha: str
    origen: str
    kg: float


class Pesos(Salida):
    items: list[Peso]


class Borrado(Salida):
    fecha: str
