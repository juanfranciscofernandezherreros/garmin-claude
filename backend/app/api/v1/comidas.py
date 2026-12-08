"""Agenda de comidas (spec 0089, T017). El texto nunca se escribe en el registro."""
from typing import Annotated

from fastapi import APIRouter, Path, Request

from app.api.app import errores
from app.schemas.apuntes import Comida, ComidaCambio, ComidaNueva, Comidas

router = APIRouter(prefix="/comidas", tags=["comidas"])
Id = Annotated[int, Path(ge=0, le=999_999_999_999_999)]


@router.get("", response_model=Comidas)
def listar(request: Request):
    return {"items": request.app.state.comidas.listar()}


@router.post("", response_model=Comida)
def crear(comida: ComidaNueva, request: Request):
    return request.app.state.comidas.crear(comida.fecha, comida.momento, comida.texto)


@router.patch("/{comida_id}", response_model=Comida, responses=errores(404))
def cambiar(comida_id: Id, cambio: ComidaCambio, request: Request):
    return request.app.state.comidas.cambiar(comida_id, cambio.momento, cambio.texto)


@router.delete("/{comida_id}", response_model=Comida, responses=errores(404))
def borrar(comida_id: Id, request: Request):
    return request.app.state.comidas.borrar(comida_id)
