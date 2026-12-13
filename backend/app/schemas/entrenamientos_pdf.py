"""Modelos cerrados de la importación del PDF mensual y de su publicación (spec 0098).

Los pasos son los mismos al interpretar, al guardar y al confirmar: el servidor vuelve a validarlos siempre. Duración en
segundos, distancia en metros y ritmo en segundos por kilómetro.
"""
from datetime import date
from typing import Annotated, Literal, Optional, Union
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt, StringConstraints, model_validator

MAXIMO_PASOS = 100
Nombre = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
EstadoPublicacion = Literal["en_progreso", "programado", "creado_sin_programar", "resultado_desconocido", "fallido"]


class Cerrado(BaseModel):
    model_config = ConfigDict(extra="forbid")


class RitmoPdf(Cerrado):
    """Objetivo de ritmo que figura en el PDF: el lento es el número mayor."""
    lento: StrictInt = Field(ge=120, le=900)
    rapido: StrictInt = Field(ge=120, le=900)

    @model_validator(mode="after")
    def _orden(self):
        if self.rapido > self.lento:
            raise ValueError("el ritmo rápido no puede ser más lento que el lento")
        return self


class PasoPdf(Cerrado):
    tipo: Literal["warmup", "interval", "recovery", "cooldown"]
    fin: Literal["time", "distance", "lap.button"]
    valor: Optional[float] = Field(default=None, gt=0, le=100_000, allow_inf_nan=False)
    ritmo: Optional[RitmoPdf] = None

    @model_validator(mode="after")
    def _valor(self):
        if (self.fin == "lap.button") != (self.valor is None):
            raise ValueError("tiempo y distancia llevan valor; el botón de vuelta, no")
        return self


class RepeticionPdf(Cerrado):
    """Un solo nivel: dentro no puede haber otro grupo."""
    tipo: Literal["repeat"]
    repeticiones: StrictInt = Field(ge=2, le=99)
    pasos: list[PasoPdf] = Field(min_length=1, max_length=20)


PasoSesion = Annotated[Union[PasoPdf, RepeticionPdf], Field(discriminator="tipo")]


class SesionPdf(Cerrado):
    """Una sesión interpretada tal como se enseña: sin texto del PDF ni evidencias."""
    id: UUID
    fecha: Optional[date]
    deporte: Literal["carrera", "otro"]
    nombre: str
    pasos: list[PasoSesion]
    avisos: list[str]
    publicable: bool
    compatible: bool
    destacada: bool


class ImportacionPdf(Cerrado):
    importacionId: UUID
    expiraEn: str
    sesiones: list[SesionPdf]


class EntrenamientoPdf(Cerrado):
    """Lo que la persona ha revisado y quizá corregido."""
    nombre: Nombre
    fecha: date
    deporte: Literal["carrera"]
    pasos: list[PasoSesion] = Field(min_length=1, max_length=MAXIMO_PASOS)


class PublicacionPdf(Cerrado):
    importacionId: UUID
    sesionId: UUID
    confirmada: Optional[StrictBool] = None
    entrenamiento: EntrenamientoPdf


class ResultadoPublicacionPdf(Cerrado):
    idempotencyKey: UUID
    estado: EstadoPublicacion
    fechaProgramada: Optional[date]
    mensaje: str
    idSesionPlan: Optional[UUID] = None
    puedeReprogramar: bool = False
    aviso: Optional[str] = None
    incierta: bool = False  # no se sabe si se creó o si quedó programada
    duplicada: bool = False  # ya existía la misma sesión: no se ha enviado nada


class PendientePublicacion(Cerrado):
    """Una publicación sin resolver o sin programar, recuperada de la base (spec 0099)."""
    idempotencyKey: UUID
    idSesionPlan: Optional[UUID]
    nombre: Optional[str]
    detalleDisponible: bool
    fechaProgramada: Optional[date]
    estado: Literal["en_progreso", "creado_sin_programar", "resultado_desconocido"]
    puedeReprogramar: bool
    incierta: bool
    mensaje: str
    aviso: Optional[str] = None


class PendientesPublicacion(Cerrado):
    pendientes: list[PendientePublicacion]
