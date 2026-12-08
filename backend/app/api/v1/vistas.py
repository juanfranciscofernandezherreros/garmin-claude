"""GET /api/v1/vistas y /comparacion (spec 0089, T057). Solo lectura: no escriben ni llaman fuera."""
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Query, Request

from app.api.app import errores
from app.api.errors import ApiErrorException
from app.api.v1.dashboard import leer_dashboard
from app.schemas.vistas import ComparacionResponse, VistasResponse
from app.services import vistas_service

router = APIRouter()
Id = Annotated[int, Query(ge=0, le=999_999_999_999_999)]


@router.get("/vistas", tags=["vistas"], response_model=VistasResponse)
def vistas(request: Request):
    r = leer_dashboard(request.app)
    return vistas_service.componer(r.data, r.details, r.plan, datetime.now().astimezone())


@router.get("/comparacion", tags=["vistas"], response_model=ComparacionResponse, responses=errores(404, 422))
def comparacion(a: Id, b: Id, request: Request):
    if a == b:
        raise ApiErrorException(422, "validacion", "Elige dos actividades distintas.")
    return vistas_service.comparacion(leer_dashboard(request.app).data, a, b)
