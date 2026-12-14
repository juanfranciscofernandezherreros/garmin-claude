"""Recalcular las dos semanas siguientes (spec 0103). El GET no escribe nada."""
from fastapi import APIRouter, Request

from app.schemas.recalculo import Recalculo

router = APIRouter(prefix="/recalculo", tags=["recalculo"])


@router.get("", response_model=Recalculo)
def proponer(request: Request):
    return request.app.state.recalculo.proponer()


@router.post("", response_model=Recalculo)
def aplicar(request: Request):
    resultado = request.app.state.recalculo.aplicar()
    request.app.state.cache.olvidar()
    return resultado
