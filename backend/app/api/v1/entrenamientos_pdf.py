"""Importar el PDF mensual y crear en Garmin una sesión revisada (spec 0098).

Los errores llevan mensajes fijos: nunca texto del PDF, de la IA ni de Garmin.
"""
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Header, Request
from fastapi.concurrency import run_in_threadpool

from app.api.app import errores
from app.api.errors import ApiErrorException
from app.config import settings as s
from app.integrations.ollama_local import IaNoDisponible
from app.schemas.entrenamientos_pdf import (ImportacionPdf, PendientesPublicacion, PublicacionPdf,
                                          ResultadoPublicacionPdf)
from app.services.importador_pdf_entrenamientos import PdfNoValido, SinSesiones
from app.services.publicacion_entrenamiento import NoCompatible

router = APIRouter(prefix="/entrenamientos-pdf", tags=["entrenamientos"])


async def _leer_pdf(request):
    """El cuerpo, contando mientras llega: nunca se guardan en memoria más bytes que el límite."""
    trozos, total = [], 0
    async for trozo in request.stream():
        total += len(trozo)
        if total > s.MAXIMO_PDF_BYTES:
            raise ApiErrorException(413, "demasiado_grande", "El PDF supera los 10 MB.")
        trozos.append(trozo)
    return b"".join(trozos)


@router.post("/interpretar", response_model=ImportacionPdf, responses=errores(413),
             openapi_extra={"requestBody": {"required": True, "content": {
                 "application/pdf": {"schema": {"type": "string", "format": "binary"}}}}})
async def interpretar(request: Request):
    if request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/pdf":
        raise ApiErrorException(400, "pdf_no_valido", "El fichero tiene que ser un PDF.")
    datos = await _leer_pdf(request)
    try:
        return await run_in_threadpool(request.app.state.importador.interpretar, datos)
    except PdfNoValido as e:
        raise ApiErrorException(400, "pdf_no_valido", str(e)) from None
    except SinSesiones as e:
        raise ApiErrorException(422, "sin_sesiones", str(e)) from None
    except IaNoDisponible as e:
        raise ApiErrorException(503, "sin_ia", str(e)) from None


@router.get("/publicaciones", response_model=PendientesPublicacion)
def pendientes(request: Request):
    """Publicaciones sin resolver o sin programar. Solo lee la base local."""
    return request.app.state.publicador.pendientes()


@router.post("/publicaciones", response_model=ResultadoPublicacionPdf, responses=errores(404))
def publicar(publicacion: PublicacionPdf, request: Request,
             idempotency_key: Annotated[UUID, Header(alias="Idempotency-Key")]):
    try:
        return request.app.state.publicador.publicar(idempotency_key, publicacion)
    except NoCompatible as e:
        raise ApiErrorException(422, "no_compatible", str(e)) from None


@router.post("/publicaciones/{idempotencyKey}/programar", response_model=ResultadoPublicacionPdf,
             responses=errores(404))
def reprogramar(idempotencyKey: UUID, request: Request):
    """Reintenta solo la programación de una sesión que quedó creada sin programar."""
    return request.app.state.publicador.reprogramar(idempotencyKey)
