"""Esquemas de notas y comidas (spec 0089, T017; contracts/api-v1.md). Campos desconocidos: 422."""
from pydantic import StrictInt, StrictStr

from app.schemas.common import Entrada, Salida


class NotaNueva(Entrada):
    fecha: StrictStr
    texto: StrictStr


class NotaCambio(Entrada):
    texto: StrictStr


class Nota(Salida):
    id: int
    fecha: str
    texto: str


class Notas(Salida):
    items: list[Nota]


class ComidaNueva(Entrada):
    fecha: StrictStr
    momento: StrictInt
    texto: StrictStr


class ComidaCambio(Entrada):
    momento: StrictInt
    texto: StrictStr


class Comida(Salida):
    id: int
    fecha: str
    momento: int
    texto: str


class Comidas(Salida):
    items: list[Comida]
