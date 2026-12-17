"""Cuenta propia (spec 0106, T031 y T049). Lo que no es de la cuenta de la petición no existe para esta ruta."""
from fastapi import APIRouter

from app.api.app import errores
from app.schemas.cuenta import CuentaCambio, CuentaResponse, PrivacidadCambio
from app.services import cuenta_service

router = APIRouter(prefix="/cuenta", tags=["cuenta"])


@router.get("", response_model=CuentaResponse)
def leer():
    return cuenta_service.perfil()


@router.patch("", response_model=CuentaResponse, responses=errores(422))
def cambiar(cambio: CuentaCambio):
    return cuenta_service.cambiar_perfil(cambio.nombre_visible, cambio.preferencias, cambio.quitar_nombre)


@router.put("/privacidad", response_model=CuentaResponse, responses=errores(422))
def privacidad(cambio: PrivacidadCambio):
    return cuenta_service.privacidad(cambio.finalidad, cambio.aceptada, cambio.version_aviso)
