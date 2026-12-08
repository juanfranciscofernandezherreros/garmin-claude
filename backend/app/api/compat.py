"""Rutas antiguas sobre los mismos casos de uso (spec 0089, T042; contracts/api-v1.md «Compatibilidad»).

Mismas rutas y formas que notas_local.py (listas sueltas y errores {"error": …}), sin lógica propia: validan con las
reglas de los servicios y llaman a lo mismo que /api/v1. Las defensas son las de la API nueva. No entran en el
contrato generado. La sincronización responde 503 donde la antigua daba 502 o 504, y con el mismo mensaje.
"""
import json
from datetime import datetime

from fastapi import APIRouter, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.routing import APIRoute

from app.api.app import RUTA_DOCS
from app.api.v1.dashboard import leer_dashboard
from app.api.v1.notas import Id
from app.domain.errors import (Conflicto, ErrorDashboard, ErrorLectura, ErrorSincronizacion, NoExiste,
                               ReglaIncumplida)
from app.services import vistas_service
from app.services.apuntes_service import fecha_valida, momento_valido, texto_valido

ESTADOS = ((ReglaIncumplida, 400), (NoExiste, 404), (Conflicto, 409), (ErrorSincronizacion, 503),
           (ErrorDashboard, 503), (ErrorLectura, 503))


def error(estado, mensaje):
    return JSONResponse(status_code=estado, content={"error": mensaje})


class RutaAntigua(APIRoute):
    """Los errores con la forma de siempre."""

    def get_route_handler(self):
        original = super().get_route_handler()

        async def manejar(request: Request):
            try:
                return await original(request)
            except RequestValidationError:
                return error(404, "No existe.")
            except tuple(clase for clase, _ in ESTADOS) as e:
                estado = next(n for clase, n in ESTADOS if isinstance(e, clase))
                mensaje = f"Sin conexión con la base: {e}." if estado == 503 and type(e) is ErrorLectura else str(e)
                return error(estado, mensaje)
            except Exception as e:  # noqa: BLE001 — el detalle puede llevar datos de la conexión
                return error(500, f"No se ha podido completar ({type(e).__name__}).")

        return manejar


router = APIRouter(prefix="/api", route_class=RutaAntigua, include_in_schema=False)


async def _cuerpo(request):
    crudo = await request.body()
    if not crudo:
        raise ReglaIncumplida("Petición vacía o demasiado grande.")
    try:
        datos = json.loads(crudo.decode("utf-8"))
    except ValueError:
        raise ReglaIncumplida("Datos no válidos.") from None
    if not isinstance(datos, dict):
        raise ReglaIncumplida("Datos no válidos.")
    return datos


def _texto(datos):
    texto = datos.get("texto")
    return texto_valido(texto if isinstance(texto, str) else "")


def _momento(datos):
    momento = datos.get("momento")
    return momento_valido(momento if type(momento) is int else 0)


@router.get("/datos")
def datos(request: Request):
    r = leer_dashboard(request.app)
    leido = datetime.fromisoformat(r.generated_at).strftime("%d/%m/%Y %H:%M")
    vistas = vistas_service.componer(r.data, r.details, r.plan, datetime.now())["views"]
    return {"D": r.data, "X": r.details, "PL": r.plan, "V": vistas_service.para_pagina(vistas), "leido": leido}


@router.get("/notas")
def notas(request: Request):
    return request.app.state.notas.listar()


@router.post("/notas")
async def crear_nota(request: Request):
    d = await _cuerpo(request)
    return [request.app.state.notas.crear(fecha_valida(str(d.get("fecha"))), _texto(d))]


@router.patch("/notas/{id}")
async def cambiar_nota(id: Id, request: Request):
    return [request.app.state.notas.cambiar(id, _texto(await _cuerpo(request)))]


@router.delete("/notas/{id}")
def borrar_nota(id: Id, request: Request):
    return [request.app.state.notas.borrar(id)]


@router.get("/comidas")
def comidas(request: Request):
    return request.app.state.comidas.listar()


@router.post("/comidas")
async def crear_comida(request: Request):
    d = await _cuerpo(request)
    return [request.app.state.comidas.crear(fecha_valida(str(d.get("fecha"))), _momento(d), _texto(d))]


@router.patch("/comidas/{id}")
async def cambiar_comida(id: Id, request: Request):
    d = await _cuerpo(request)
    return [request.app.state.comidas.cambiar(id, _momento(d), _texto(d))]


@router.delete("/comidas/{id}")
def borrar_comida(id: Id, request: Request):
    return [request.app.state.comidas.borrar(id)]


@router.post("/sincronizar")
def sincronizar(request: Request):
    return {"ok": True, "resumen": request.app.state.sincronizar()["resumen"]}


@router.get("/openapi.json")
def openapi(request: Request):
    return request.app.openapi()


@router.get("/docs")
def docs():
    return RedirectResponse(RUTA_DOCS)
