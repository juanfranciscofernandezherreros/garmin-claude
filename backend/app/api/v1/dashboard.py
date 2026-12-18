"""GET /api/v1/dashboard, /estado y /health (specs 0089, 0090, 0091 y 0096)."""
from typing import Annotated, Optional

from fastapi import APIRouter, Header, Request, Response

from app.schemas.dashboard import DashboardResponse, EstadoResponse, HealthResponse

router = APIRouter()


@router.get("/health", tags=["estado"], response_model=HealthResponse)
def health():
    return {"status": "ok", "api_version": "v1"}


@router.get("/dashboard", tags=["dashboard"], response_model=DashboardResponse,
            responses={304: {"description": "Sin cambios desde la marca de If-None-Match"}})
def dashboard(request: Request, response: Response, fresco: bool = False,
              if_none_match: Annotated[Optional[str], Header()] = None):
    marca, datos = request.app.state.cache.dashboard(fresco, if_none_match)
    if datos is None:
        return Response(status_code=304, headers={"ETag": marca})
    if marca:
        response.headers["ETag"] = marca
    return datos


@router.get("/estado", tags=["dashboard"], response_model=EstadoResponse,
            responses={304: {"description": "Sin cambios desde la marca de If-None-Match"}})
def estado(request: Request, response: Response, fresco: bool = False,
           if_none_match: Annotated[Optional[str], Header()] = None):
    """Cabecera y pie de la página sin el cuerpo de /dashboard (2-3 MB con el histórico entero)."""
    marca, datos = request.app.state.cache.dashboard(fresco, if_none_match)
    if datos is None:
        return Response(status_code=304, headers={"ETag": marca})
    if marca:
        response.headers["ETag"] = marca
    return EstadoResponse(version=datos.version, generated_at=datos.generated_at, actividades=len(datos.data),
                          sync=datos.sync, capabilities=datos.capabilities, estado_datos=datos.estado_datos,
                          estado_plan=datos.estado_plan)
