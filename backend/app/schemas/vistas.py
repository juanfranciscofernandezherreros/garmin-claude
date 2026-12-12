"""Vistas calculadas y comparación (spec 0089, T057; contracts/api-v1.md)."""
from typing import Optional

from app.schemas.common import Salida


class VistasResponse(Salida):
    version: int
    generated_at: str
    today: str
    views: dict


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
