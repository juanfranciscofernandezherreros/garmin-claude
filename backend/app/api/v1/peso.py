"""Pesajes (spec 0091). Solo se escriben y borran los apuntados a mano."""
from fastapi import APIRouter, Request

from app.api.app import errores
from app.schemas.peso import Borrado, Peso, PesoNuevo, Pesos
from app.services import cuenta_service

router = APIRouter(prefix="/peso", tags=["peso"])


@router.get("", response_model=Pesos)
def listar(request: Request):
    return {"items": request.app.state.pesos.listar()}


@router.put("/{fecha}", response_model=Peso)
def poner(fecha: str, peso: PesoNuevo, request: Request):
    cuenta_service.exigir_permiso_salud()  # spec 0106
    return request.app.state.pesos.poner(fecha, peso.kg)


@router.delete("/{fecha}", response_model=Borrado, responses=errores(404))
def borrar(fecha: str, request: Request):
    return request.app.state.pesos.borrar(fecha)
