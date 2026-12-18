"""Respuesta de /api/v1/dashboard (spec 0089, T013; decisiones §5). Forma fija: version, generated_at, data,
details, plan, sync y capabilities. data/details/plan conservan la forma semántica de api/datos (D, X, PL)."""
from typing import Literal, Optional

from pydantic import Field
from pydantic.json_schema import SkipJsonSchema

from app.schemas.common import Salida


class HealthResponse(Salida):
    status: Literal["ok"]
    api_version: Literal["v1"]


class SincronizacionResumen(Salida):
    ultima: Optional[str] = None
    estado: str = "desconocido"


EstadoDatos = Literal["completo", "parcial", "sin_datos"]
EstadoPlan = Literal["publicado", "ausente"]


class DashboardResponse(Salida):
    """Spec 0106: `estado_datos` y `estado_plan` dicen qué hay. Con «completo» y «publicado», la forma de siempre; si
    no, `data` y `details` vacíos y `plan` nulo: nunca cifras, consejos ni el plan de otra cuenta."""
    version: str
    generated_at: str
    data: list
    details: dict
    plan: Optional[dict]
    sync: SincronizacionResumen
    capabilities: dict
    estado_datos: EstadoDatos = "completo"
    estado_plan: EstadoPlan = "publicado"
    # Sesiones publicadas (spec 0099): van de la lectura a las vistas y no salen en /dashboard
    sesiones: SkipJsonSchema[list] = Field(default_factory=list, exclude=True)
    # La copia del calendario de Garmin (spec 0100): igual, solo para las vistas
    garmin: SkipJsonSchema[Optional[dict]] = Field(default=None, exclude=True)


class EstadoResponse(Salida):
    """Lo que la página necesita de /dashboard para su cabecera y su pie: sin las actividades ni el plan (spec 0096,
    P17). `actividades` es cuántas hay; la marca (ETag) es la misma que la de /dashboard."""
    version: str
    generated_at: str
    actividades: int
    sync: SincronizacionResumen
    capabilities: dict
    estado_datos: EstadoDatos = "completo"
    estado_plan: EstadoPlan = "publicado"
