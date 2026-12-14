"""El botón «Sincronizar» de PLAN (spec 0100). Lee Garmin y escribe en la base; en Garmin no escribe nada."""
from typing import Optional

from fastapi import APIRouter, Request

from app.api.app import errores
from app.schemas.plan_garmin import PlanSincronizado, SincronizarPlan

router = APIRouter(prefix="/plan-garmin", tags=["plan-garmin"])


@router.post("/sincronizacion", response_model=PlanSincronizado, responses=errores(409))
def sincronizar(request: Request, peticion: Optional[SincronizarPlan] = None):
    resultado = request.app.state.plan_garmin.sincronizar()
    request.app.state.cache.olvidar()
    return resultado
