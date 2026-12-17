"""Vistas calculadas y comparación (spec 0089, T057; contracts/api-v1.md)."""
from typing import Literal, Optional

from app.schemas.common import Salida


class VistasResponse(Salida):
    """Spec 0106: sin datos o sin plan, `views` es nulo y los estados dicen por qué (la web enseña cómo empezar)."""
    version: int
    generated_at: str
    today: str
    views: Optional[dict]
    estado_datos: Literal["completo", "parcial", "sin_datos"] = "completo"
    estado_plan: Literal["publicado", "ausente"] = "publicado"
    # Spec 0106 (P6): sin plan o sin actividades, lo que no depende del plan (actividades y báscula)
    parciales: Optional[dict] = None


class DetalleActividadResponse(Salida):
    """La ficha de una actividad, pedida al abrirla (spec 0096, P33): /vistas ya no lleva el detalle de todas."""
    id: int
    detalle: dict


class ComparacionResponse(Salida):
    comparable: bool
    motivo: Optional[str] = None
    ref: Optional[dict] = None
    nueva: Optional[dict] = None
    deporte: Optional[str] = None
    dias: Optional[int] = None
    parecidas: Optional[bool] = None
    avisos: list[str]
    filas: list[dict]
    resumen: list[str]
    texto: str
