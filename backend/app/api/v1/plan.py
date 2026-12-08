"""Plan de entrenamiento (specs 0089 y 0091). El contenido nunca se escribe en el registro."""
from typing import Annotated, Literal

from fastapi import APIRouter, Path, Query, Request

from app.api.app import errores
from app.domain.plan_formato import SECCIONES
from app.schemas.plan import PlanCambio, PlanEntrada, PlanResponse, PlanVersion

router = APIRouter(prefix="/plan", tags=["plan"])
Seccion = Literal[SECCIONES]
Clave = Annotated[str, Path(min_length=1, max_length=200)]
Version = Annotated[str, Query(min_length=1, max_length=64)]


@router.get("", response_model=PlanResponse)
def leer(request: Request):
    return request.app.state.plan.leer()


@router.patch("", response_model=PlanVersion)
def cambiar(cambio: PlanCambio, request: Request):
    return request.app.state.plan.cambiar(cambio.seccion, cambio.clave, cambio.datos, cambio.expected_version)


@router.put("/{seccion}/{clave:path}", response_model=PlanVersion)
def poner(seccion: Seccion, clave: Clave, entrada: PlanEntrada, request: Request):
    return request.app.state.plan.cambiar(seccion, clave, entrada.datos, entrada.expected_version)


@router.delete("/{seccion}/{clave:path}", response_model=PlanVersion, responses=errores(404))
def borrar(seccion: Seccion, clave: Clave, expected_version: Version, request: Request):
    return request.app.state.plan.borrar(seccion, clave, expected_version)
