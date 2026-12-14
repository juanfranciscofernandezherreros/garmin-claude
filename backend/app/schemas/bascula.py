"""Mediciones de la báscula (specs 0060 y 0091). Todos los campos son opcionales: lo que no llega se conserva."""
from typing import Optional

from pydantic import StrictFloat, StrictInt

from app.schemas.common import Entrada, Salida

Numero = Optional[StrictFloat | StrictInt]


class BasculaCambio(Entrada):
    peso: Numero = None
    imc: Numero = None
    puntuacion: Numero = None
    grasa: Numero = None
    grasa_perder: Numero = None
    agua: Numero = None
    visceral: Numero = None
    osea: Numero = None
    musculo: Numero = None
    proteina: Numero = None
    basal: Numero = None
    edad: Numero = None


class Medicion(Salida):
    fecha: str
    peso: Optional[float] = None
    imc: Optional[float] = None
    puntuacion: Optional[float] = None
    grasa: Optional[float] = None
    grasa_perder: Optional[float] = None
    agua: Optional[float] = None
    visceral: Optional[float] = None
    osea: Optional[float] = None
    musculo: Optional[float] = None
    proteina: Optional[float] = None
    basal: Optional[float] = None
    edad: Optional[float] = None


class Mediciones(Salida):
    items: list[Medicion]
