"""Plan (specs 0089 y 0091). Todo cambio o borrado lleva la versión que se leyó."""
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


class PlanEntrada(Entrada):
    expected_version: str = Field(min_length=1, max_length=64)
    datos: Union[dict, list, str]


class PlanVersion(Salida):
    version: str
