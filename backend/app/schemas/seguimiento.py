"""Registro diario de seguimiento (spec 0102): la sesión hecha, cómo te has encontrado y la fuerza."""
from typing import Literal

from pydantic import Field

from app.schemas.common import Entrada, Salida


class Ejercicio(Entrada):
    nombre: str = Field(max_length=80)
    hecho: bool = False
    peso: str = Field(default="", max_length=20)
    reps: str = Field(default="", max_length=20)
    rir: str = Field(default="", max_length=10)


class RegistroDatos(Entrada):
    estado: Literal["pendiente", "completado", "modificado", "no"] = "pendiente"
    km: float | None = Field(default=None, ge=0, le=100)
    minutos: float | None = Field(default=None, ge=0, le=600)
    fc_media: int | None = Field(default=None, ge=30, le=230)
    fc_max: int | None = Field(default=None, ge=30, le=230)
    desnivel: int | None = Field(default=None, ge=0, le=5000)
    rpe: int | None = Field(default=None, ge=0, le=10)
    sueno: float | None = Field(default=None, ge=0, le=16)
    fatiga: int | None = Field(default=None, ge=0, le=10)
    dolor: int | None = Field(default=None, ge=0, le=10)
    energia: int | None = Field(default=None, ge=0, le=10)
    estres: int | None = Field(default=None, ge=0, le=10)
    enfermo: bool = False
    geles: int | None = Field(default=None, ge=0, le=12)
    donde: str = Field(default="", max_length=200)
    comentarios: str = Field(default="", max_length=2000)
    ejercicios: list[Ejercicio] = Field(default_factory=list, max_length=20)


class Registro(Salida):
    fecha: str
    datos: RegistroDatos


class Registros(Salida):
    items: list[Registro]
