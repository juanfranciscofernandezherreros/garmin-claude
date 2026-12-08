"""Notas (spec 0089, T017). El texto nunca se escribe en el registro."""
from typing import Annotated

from fastapi import APIRouter, Path, Request

from app.api.app import errores
from app.schemas.apuntes import Nota, NotaCambio, NotaNueva, Notas

router = APIRouter(prefix="/notas", tags=["notas"])
Id = Annotated[int, Path(ge=0, le=999_999_999_999_999)]


@router.get("", response_model=Notas)
def listar(request: Request):
    return {"items": request.app.state.notas.listar()}


@router.post("", response_model=Nota)
def crear(nota: NotaNueva, request: Request):
    return request.app.state.notas.crear(nota.fecha, nota.texto)


@router.patch("/{nota_id}", response_model=Nota, responses=errores(404))
def cambiar(nota_id: Id, cambio: NotaCambio, request: Request):
    return request.app.state.notas.cambiar(nota_id, cambio.texto)


@router.delete("/{nota_id}", response_model=Nota, responses=errores(404))
def borrar(nota_id: Id, request: Request):
    return request.app.state.notas.borrar(nota_id)
