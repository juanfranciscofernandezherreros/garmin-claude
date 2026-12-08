"""GET /api/v1/vistas y /comparacion (spec 0089, T057). Solo lectura: no escriben ni llaman fuera."""
from typing import Annotated

from fastapi import APIRouter, Query, Request, Response

from app.api.app import errores
from app.api.errors import ApiErrorException
from app.schemas.vistas import ComparacionResponse, VistasResponse
from app.services import vistas_service

router = APIRouter()
Id = Annotated[int, Query(ge=0, le=999_999_999_999_999)]


@router.get("/vistas", tags=["vistas"], response_model=VistasResponse)
def vistas(request: Request, response: Response):
    marca, calculadas = request.app.state.cache.vistas()
    if marca:
        response.headers["ETag"] = marca
    return calculadas


@router.get("/comparacion", tags=["vistas"], response_model=ComparacionResponse, responses=errores(404, 422))
def comparacion(a: Id, b: Id, request: Request):
    if a == b:
        raise ApiErrorException(422, "validacion", "Elige dos actividades distintas.")
    return vistas_service.comparacion(request.app.state.cache.dashboard()[1].data, a, b)
