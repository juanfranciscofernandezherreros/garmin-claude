"""Plan (spec 0089, T028). Un cambio lleva siempre la versión que se leyó; la API no borra entradas."""
from typing import Literal, Union

from pydantic import Field

from app.domain.plan_formato import SECCIONES
from app.schemas.common import Entrada, Salida


class PlanResponse(Salida):
    version: str
    plan: dict


class PlanCambio(Entrada):
    expected_version: str = Field(min_length=1, max_length=64)
    seccion: Literal[SECCIONES]
    clave: str = Field(min_length=1, max_length=200)
    datos: Union[dict, list, str]


class PlanVersion(Salida):
    version: str
