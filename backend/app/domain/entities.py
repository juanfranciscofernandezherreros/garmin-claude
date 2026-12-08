"""Entidades del dominio (spec 0089, T009; data-model.md). Sin credenciales, SQL ni HTTP."""
from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class ContextoUsuario:
    """Campo canónico ContextoUsuario.user_id: toda lectura y escritura lo filtra."""
    user_id: str


@dataclass(frozen=True)
class Actividad:
    id: str
    inicio: str
    tipo: str
    nombre: Optional[str] = None
    distancia_m: Optional[float] = None
    duracion_s: Optional[float] = None


@dataclass(frozen=True)
class Nota:
    id: int
    fecha: str
    texto: str


@dataclass(frozen=True)
class Comida:
    id: int
    fecha: str
    momento: str
    texto: str


@dataclass(frozen=True)
class PesoBascula:
    fecha: str
    origen: Optional[str] = None
    campos: dict = field(default_factory=dict)


@dataclass(frozen=True)
class Plan:
    carreras: tuple = ()
    semanas: tuple = ()
    detalle: dict = field(default_factory=dict)
    dias: dict = field(default_factory=dict)
    textos: dict = field(default_factory=dict)


@dataclass(frozen=True)
class Sincronizacion:
    inicio: str
    fin: Optional[str]
    recuentos: dict
    estado: str


@dataclass(frozen=True)
class Snapshot:
    version: str
    generated_at: str
    datos: dict
