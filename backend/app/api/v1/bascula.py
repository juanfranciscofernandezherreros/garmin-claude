"""Báscula (spec 0091). Los valores nunca se escriben en el registro."""
from fastapi import APIRouter, Request

from app.api.app import errores
from app.schemas.bascula import BasculaCambio, Medicion, Mediciones
from app.schemas.peso import Borrado
from app.services import cuenta_service

router = APIRouter(prefix="/bascula", tags=["bascula"])


@router.get("", response_model=Mediciones)
def listar(request: Request):
    return {"items": request.app.state.bascula.listar()}


@router.put("/{fecha}", response_model=Medicion)
def poner(fecha: str, cambio: BasculaCambio, request: Request):
    cuenta_service.exigir_permiso_salud()  # spec 0106
    return request.app.state.bascula.poner(fecha, cambio.model_dump(exclude_unset=True))


@router.delete("/{fecha}", response_model=Borrado, responses=errores(404))
def borrar(fecha: str, request: Request):
    return request.app.state.bascula.borrar(fecha)
