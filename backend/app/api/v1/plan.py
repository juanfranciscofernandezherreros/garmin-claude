"""Plan de entrenamiento (spec 0089, T028). El contenido nunca se escribe en el registro."""
from fastapi import APIRouter, Request

from app.schemas.plan import PlanCambio, PlanResponse, PlanVersion

router = APIRouter(prefix="/plan", tags=["plan"])


@router.get("", response_model=PlanResponse)
def leer(request: Request):
    return request.app.state.plan.leer()


@router.patch("", response_model=PlanVersion)
def cambiar(cambio: PlanCambio, request: Request):
    return request.app.state.plan.cambiar(cambio.seccion, cambio.clave, cambio.datos, cambio.expected_version)
