"""Seguimiento diario (spec 0102)."""
from datetime import date

from fastapi import APIRouter, Request

from app.schemas.seguimiento import Registro, RegistroDatos, Registros
from app.services import cuenta_service

router = APIRouter(prefix="/seguimiento", tags=["seguimiento"])


@router.get("", response_model=Registros)
def listar(request: Request):
    return {"items": request.app.state.seguimiento.listar()}


@router.put("/{fecha}", response_model=Registro)
def guardar(fecha: date, datos: RegistroDatos, request: Request):
    cuenta_service.exigir_permiso_salud()  # spec 0106
    return request.app.state.seguimiento.guardar(fecha.isoformat(), datos.model_dump())


@router.delete("/{fecha}", response_model=Registros)
def borrar(fecha: date, request: Request):
    return {"items": request.app.state.seguimiento.borrar(fecha.isoformat())}
