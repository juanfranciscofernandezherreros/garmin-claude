"""Plan (specs 0089 y 0091). Todo cambio o borrado lleva la versión que se leyó."""
from typing import Literal, Optional, Union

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


class BorradorResponse(Salida):
    """Spec 0106: el borrador propio, parcial ({sección: {clave: datos}}), con su versión."""
    version: int
    contenido: dict


class BorradorEntrada(Entrada):
    expected_version: int = Field(ge=0, le=2_000_000_000)
    datos: Union[dict, list, str]


class BorradorPublicar(Entrada):
    confirmar: Literal[True]
    version_borrador: int = Field(ge=1, le=2_000_000_000)
    expected_version: Optional[str] = Field(default=None, min_length=1, max_length=64)


class BorradoBorrador(Salida):
    borrado: bool
