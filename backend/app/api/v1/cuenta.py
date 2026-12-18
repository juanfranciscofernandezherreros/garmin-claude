"""Cuenta propia (spec 0106, T031 y T049). Lo que no es de la cuenta de la petición no existe para esta ruta."""
from typing import Annotated

from fastapi import APIRouter, Header, Query

from app.api.app import errores
from app.api.errors import ApiErrorException
from app.schemas.cuenta import (CuentaCambio, CuentaResponse, EliminacionEntrada, EliminacionResponse, ExportacionInicio,
                                ExportacionPagina, PrivacidadCambio)
from app.services import cuenta_service, eliminacion_cuenta, exportacion_cuenta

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


# Exportación y eliminación (T050 y T051). La reautenticación reciente la exige el BFF antes de llegar aquí.
@router.post("/exportacion", response_model=ExportacionPagina, responses=errores(422))
def exportar(entrada: ExportacionInicio):
    return exportacion_cuenta.iniciar(entrada.confirmar)


@router.get("/exportacion", response_model=ExportacionPagina, responses=errores(404, 409))
def exportar_siguiente(cursor: Annotated[str, Query(min_length=10, max_length=2048)]):
    return exportacion_cuenta.seguir(cursor)


@router.post("/eliminacion", response_model=EliminacionResponse, responses=errores(403, 422))
def eliminar(entrada: EliminacionEntrada,
             idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=8, max_length=64)]):
    if not idempotency_key.replace("-", "").isalnum():
        raise ApiErrorException(422, "validacion", "Clave de idempotencia no válida.")
    return eliminacion_cuenta.eliminar(entrada.confirmacion)
