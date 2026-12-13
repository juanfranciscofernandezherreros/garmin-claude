"""Descargar, comparar y sincronizar el plan con Garmin (spec 0100).

Solo «confirmar» escribe en Garmin, y solo con confirmación. El usuario no viene nunca en la petición y los errores
llevan mensajes fijos.
"""
from uuid import UUID

from fastapi import APIRouter, Request

from app.api.app import errores
from app.schemas.plan_garmin import (ComparacionPlan, Confirmacion, EstadoSincronizacion, Intervalo, ListaOperaciones,
                                     OperacionPlan, Preparacion, Resolucion, ResultadoDescarga, ResultadoPreparacion)

router = APIRouter(prefix="/plan-garmin", tags=["plan-garmin"])


@router.get("/estado", response_model=EstadoSincronizacion)
def estado(request: Request):
    return request.app.state.plan_garmin.sincronizador.estado()


@router.post("/descarga", response_model=ResultadoDescarga, responses=errores(409))
def descargar(intervalo: Intervalo, request: Request):
    """Lee el calendario de Garmin y guarda una copia local. No escribe en Garmin."""
    return request.app.state.plan_garmin.descargador.descargar(intervalo.desde, intervalo.hasta)


@router.get("/diferencias", response_model=ComparacionPlan)
def diferencias(request: Request):
    """La última comparación guardada."""
    return request.app.state.plan_garmin.comparador.actuales()


@router.post("/comparacion", response_model=ComparacionPlan)
def comparar(intervalo: Intervalo, request: Request):
    """Compara el plan con la copia descargada. No llama a Garmin."""
    return request.app.state.plan_garmin.comparador.comparar(intervalo.desde, intervalo.hasta)


@router.post("/sincronizacion/preparar", response_model=ResultadoPreparacion, responses=errores(404))
def preparar(preparacion: Preparacion, request: Request):
    """Dice qué se haría y cuántas escrituras en Garmin son. No llama a Garmin."""
    return request.app.state.plan_garmin.sincronizador.preparar(
        [(str(s.diferenciaId), s.decision) for s in preparacion.selecciones])


@router.post("/sincronizacion/confirmar", response_model=ListaOperaciones, responses=errores(404, 409))
def confirmar(confirmacion: Confirmacion, request: Request):
    return request.app.state.plan_garmin.sincronizador.confirmar(
        [str(i) for i in confirmacion.operaciones], confirmacion.escriturasGarmin, confirmacion.confirmada)


@router.get("/operaciones", response_model=ListaOperaciones)
def operaciones(request: Request):
    return request.app.state.plan_garmin.sincronizador.historial()


@router.post("/operaciones/{idOperacion}/resolver", response_model=OperacionPlan, responses=errores(404, 409))
def resolver(idOperacion: UUID, resolucion: Resolucion, request: Request):
    """Consulta Garmin (solo lectura) o apunta lo comprobado a mano. Nunca reenvía."""
    return request.app.state.plan_garmin.sincronizador.resolver(str(idOperacion), resolucion.modo,
                                                                resolucion.resultado)


@router.post("/operaciones/{idOperacion}/reintentar", response_model=OperacionPlan, responses=errores(404, 409))
def reintentar(idOperacion: UUID, request: Request):
    """Devuelve a «pendiente» lo rechazado; hay que confirmarlo otra vez."""
    return request.app.state.plan_garmin.sincronizador.reintentar(str(idOperacion))
