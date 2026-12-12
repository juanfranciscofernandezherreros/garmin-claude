"""Respuesta de /api/v1/dashboard (spec 0089, T013; decisiones §5). Forma fija: version, generated_at, data,
details, plan, sync y capabilities. data/details/plan conservan la forma semántica de api/datos (D, X, PL)."""
from typing import Literal, Optional

from app.schemas.common import Salida


class HealthResponse(Salida):
    status: Literal["ok"]
    api_version: Literal["v1"]


class SincronizacionResumen(Salida):
    ultima: Optional[str] = None
    estado: str = "desconocido"


class DashboardResponse(Salida):
    version: str
    generated_at: str
    data: list
    details: dict
    plan: dict
    sync: SincronizacionResumen
    capabilities: dict


class EstadoResponse(Salida):
    """Lo que la página necesita de /dashboard para su cabecera y su pie: sin las actividades ni el plan (spec 0096,
    P17). `actividades` es cuántas hay; la marca (ETag) es la misma que la de /dashboard."""
    version: str
    generated_at: str
    actividades: int
    sync: SincronizacionResumen
    capabilities: dict
