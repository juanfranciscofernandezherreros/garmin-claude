"""Identidad verificada de una petición (spec 0106, T014). Dominio puro: sin base, sin red, sin entorno.

En la nube la fija la entrada de Lambda (o el MCP) tras validarla, en una `ContextVar`: se restablece en `finally` y
FastAPI la copia a los hilos de sus rutas síncronas. Nunca sale de una cabecera, de un parámetro ni del entorno.
"""
from contextvars import ContextVar
from dataclasses import dataclass

ROLES = frozenset({"propietario", "usuario"})
ESTADOS = frozenset({"activo"})  # solo una cuenta activa usa el producto


@dataclass(frozen=True)
class Identidad:
    """Identidad verificada e inmutable de una petición: id interno, rol y estado."""
    user_id: int
    rol: str
    estado: str = "activo"

    def __post_init__(self):
        if type(self.user_id) is not int or not 0 < self.user_id < 2 ** 63:
            raise ValueError("identidad sin usuario válido")
        if self.rol not in ROLES or self.estado not in ESTADOS:
            raise ValueError("identidad sin rol o estado válido")

    @property
    def propietario(self):
        return self.rol == "propietario"


_PETICION: ContextVar = ContextVar("identidad_peticion", default=None)


def identidad_peticion():
    return _PETICION.get()


def fijar(identidad):
    """Fija la identidad de la petición en curso; devuelve la marca para `restablecer` en `finally`."""
    if not isinstance(identidad, Identidad):
        raise TypeError("identidad no válida")
    return _PETICION.set(identidad)


def restablecer(marca):
    _PETICION.reset(marca)


class SoloPropietario(Exception):
    """Operación reservada a la cuenta propietaria (Garmin, IA, MCP): una cuenta ordinaria no la usa (spec 0106)."""


def exigir_propietario():
    """Tercera barrera, después del BFF y de la Lambda: con una petición de una cuenta ordinaria, SoloPropietario.
    Sin petición en curso (el PC, sus órdenes) no cambia nada."""
    identidad = _PETICION.get()
    if identidad is not None and not identidad.propietario:
        raise SoloPropietario("Esta operación no está disponible para tu cuenta.")
