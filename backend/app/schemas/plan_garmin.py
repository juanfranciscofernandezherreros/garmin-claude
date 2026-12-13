"""Formas de la descarga, comparación y sincronización del plan con Garmin (spec 0100).

Ninguna respuesta lleva credenciales ni respuestas completas de Garmin, y ninguna petición lleva un usuario.
"""
from datetime import date
from typing import Literal, Optional
from uuid import UUID

from pydantic import Field, StrictBool, StrictInt, model_validator

from app.schemas.entrenamientos_pdf import Cerrado, PasoSesion

MAXIMO_DIAS = 366
MAXIMO_SELECCION = 100

Deporte = Literal["carrera", "otro"]
EstadoDetalle = Literal["completo", "incompleto"]
TipoDiferencia = Literal["coincidente", "solo_local", "solo_garmin", "modificada", "cancelada", "posible_duplicado",
                         "conflicto"]
Decision = Literal["conservar_plan", "conservar_garmin", "conservar_ambas", "cancelar"]
Accion = Literal["crear", "actualizar", "cancelar"]
Direccion = Literal["a_garmin", "a_plan"]
EstadoOperacion = Literal["pendiente", "confirmada", "en_curso", "aplicada", "rechazada", "error", "incierta",
                          "resuelta"]


class Intervalo(Cerrado):
    desde: date
    hasta: date

    @model_validator(mode="after")
    def _orden(self):
        if self.hasta < self.desde:
            raise ValueError("el final no puede ser anterior al principio")
        if (self.hasta - self.desde).days >= MAXIMO_DIAS:
            raise ValueError("el intervalo no puede pasar de un año")
        return self


class SesionGarmin(Cerrado):
    """Una sesión descargada: nada que Garmin no haya entregado."""
    id: UUID
    fecha: date
    titulo: str
    deporte: Deporte
    pasos: Optional[list[PasoSesion]]
    detalle: EstadoDetalle
    cancelada: bool = False
    desaparecida: bool = False


class Descarga(Cerrado):
    desde: date
    hasta: date
    consultadaEn: Optional[str]
    sesiones: int
    incompletas: int
    actualizada: bool  # False: el último intento falló y lo que se ve es la copia anterior
    ultimoIntento: str


class ResultadoDescarga(Cerrado):
    descarga: Descarga
    sesiones: list[SesionGarmin]
    descartadas: int  # sin fecha legible: no se guardan


class LadoDiferencia(Cerrado):
    fecha: date
    titulo: str
    deporte: Deporte
    conPasos: bool
    cancelada: bool


class OperacionPrevista(Cerrado):
    accion: Accion
    direccion: Direccion


class OpcionDiferencia(Cerrado):
    decision: Decision
    operaciones: list[OperacionPrevista]


class DiferenciaPlan(Cerrado):
    id: UUID
    tipo: TipoDiferencia
    motivo: str
    local: Optional[LadoDiferencia]
    garmin: Optional[LadoDiferencia]
    decision: Optional[Decision]
    sugerida: Optional[Decision]
    opciones: list[OpcionDiferencia]
    bloqueo: Optional[str]


class ComparacionPlan(Cerrado):
    desde: Optional[date]
    hasta: Optional[date]
    comparadaEn: Optional[str]
    actualizada: bool
    diferencias: list[DiferenciaPlan]


class Seleccion(Cerrado):
    diferenciaId: UUID
    decision: Decision


class Preparacion(Cerrado):
    selecciones: list[Seleccion] = Field(min_length=1, max_length=MAXIMO_SELECCION)


class OperacionPlan(Cerrado):
    id: UUID
    diferenciaId: Optional[UUID]
    accion: Accion
    direccion: Direccion
    estado: EstadoOperacion
    fecha: date
    titulo: str
    resultado: Optional[str]
    creadaEn: str
    confirmadaEn: Optional[str]
    actualizadaEn: str


class Bloqueo(Cerrado):
    diferenciaId: UUID
    motivo: str


class ResultadoPreparacion(Cerrado):
    operaciones: list[OperacionPlan]
    escriturasGarmin: int
    bloqueos: list[Bloqueo]


class Confirmacion(Cerrado):
    operaciones: list[UUID] = Field(min_length=1, max_length=MAXIMO_SELECCION * 2)
    escriturasGarmin: StrictInt = Field(ge=0)  # las que la persona ha visto: si no coinciden, no se escribe nada
    confirmada: Optional[StrictBool] = None


class ListaOperaciones(Cerrado):
    operaciones: list[OperacionPlan]


class Resolucion(Cerrado):
    """«consultar» solo lee Garmin; «manual» apunta lo que la persona ha comprobado. Ninguna reenvía nada."""
    modo: Literal["consultar", "manual"]
    resultado: Optional[Literal["aplicada", "no_aplicada"]] = None

    @model_validator(mode="after")
    def _manual(self):
        if (self.modo == "manual") != (self.resultado is not None):
            raise ValueError("el resultado va solo, y siempre, con el modo manual")
        return self


class UltimaComparacion(Cerrado):
    desde: date
    hasta: date
    comparadaEn: str


class EstadoSincronizacion(Cerrado):
    descarga: Optional[Descarga]
    comparacion: Optional[UltimaComparacion]
    pendientes: int
    conflictos: int
    inciertas: int
