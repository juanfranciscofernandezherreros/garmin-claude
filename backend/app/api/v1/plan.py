"""Plan de entrenamiento (specs 0089 y 0091). El contenido nunca se escribe en el registro."""
from typing import Annotated, Literal

from fastapi import APIRouter, Path, Query, Request

from app.api.app import errores
from app.domain.plan_formato import SECCIONES
from app.schemas.plan import (BorradoBorrador, BorradorEntrada, BorradorPublicar, BorradorResponse, PlanCambio,
                              PlanEntrada, PlanResponse, PlanVersion)
from app.services import plan_borrador_service

router = APIRouter(prefix="/plan", tags=["plan"])
Seccion = Literal[SECCIONES]
Clave = Annotated[str, Path(min_length=1, max_length=200)]
Version = Annotated[str, Query(min_length=1, max_length=64)]
VersionBorrador = Annotated[int, Query(ge=1, le=2_000_000_000)]


@router.get("", response_model=PlanResponse, responses=errores(404))
def leer(request: Request):
    """Spec 0106: 404 `sin_plan` si la cuenta todavía no tiene plan publicado (no es un error del plan)."""
    return request.app.state.plan.leer()


# Borrador del plan propio (spec 0106, T030). Antes que las rutas /{seccion}/{clave}: «borrador» no es una sección.
@router.get("/borrador", response_model=BorradorResponse, responses=errores(404))
def leer_borrador():
    return plan_borrador_service.leer()


@router.put("/borrador/{seccion}/{clave:path}", response_model=BorradorResponse, responses=errores(409))
def poner_en_borrador(seccion: Seccion, clave: Clave, entrada: BorradorEntrada):
    return plan_borrador_service.poner(seccion, clave, entrada.datos, entrada.expected_version)


@router.delete("/borrador/{seccion}/{clave:path}", response_model=BorradorResponse, responses=errores(404, 409))
def quitar_del_borrador(seccion: Seccion, clave: Clave, expected_version: VersionBorrador):
    return plan_borrador_service.quitar(seccion, clave, expected_version)


@router.delete("/borrador", response_model=BorradoBorrador, responses=errores(404, 409))
def borrar_borrador(expected_version: VersionBorrador):
    return plan_borrador_service.borrar(expected_version)


@router.post("/borrador/publicar", response_model=PlanVersion, responses=errores(404, 409))
def publicar_borrador(entrada: BorradorPublicar):
    """Publica el borrador entero como plan propio, en una transacción. No escribe en Garmin. La caché lo nota sola
    (la huella incluye el plan de la cuenta)."""
    return plan_borrador_service.publicar(entrada.version_borrador, entrada.expected_version)


@router.patch("", response_model=PlanVersion)
def cambiar(cambio: PlanCambio, request: Request):
    return request.app.state.plan.cambiar(cambio.seccion, cambio.clave, cambio.datos, cambio.expected_version)


@router.put("/{seccion}/{clave:path}", response_model=PlanVersion)
def poner(seccion: Seccion, clave: Clave, entrada: PlanEntrada, request: Request):
    return request.app.state.plan.cambiar(seccion, clave, entrada.datos, entrada.expected_version)


@router.delete("/{seccion}/{clave:path}", response_model=PlanVersion, responses=errores(404))
def borrar(seccion: Seccion, clave: Clave, expected_version: Version, request: Request):
    return request.app.state.plan.borrar(seccion, clave, expected_version)
