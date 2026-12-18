"""Cuenta propia (spec 0106, T031 y T049). Sin sujeto del proveedor, correo, roles internos ni datos de otras cuentas."""
from typing import Literal, Optional

from pydantic import Field

from app.schemas.common import Entrada, Salida


class EstadoPrivacidad(Salida):
    aceptada: bool
    version_aviso: str
    fecha: str


class CuentaResponse(Salida):
    nombre_visible: Optional[str] = None
    preferencias: dict
    estado: Literal["activo", "suspendido", "borrando"]
    capacidades: dict
    privacidad: dict[str, EstadoPrivacidad]
    # Opaco y distinto en cada sesión (lo pone el BFF; en el PC, «local»): separa las cachés de la web por sesión
    ambito_sesion: str


class CuentaCambio(Entrada):
    nombre_visible: Optional[str] = Field(default=None, max_length=80)
    quitar_nombre: bool = False
    preferencias: Optional[dict] = None


class PrivacidadCambio(Entrada):
    finalidad: Literal["cuenta", "salud"]
    aceptada: bool
    version_aviso: str = Field(pattern=r"^[0-9A-Za-z._-]{1,32}$")


class ExportacionInicio(Entrada):
    confirmar: Literal[True]


class ExportacionPagina(Salida):
    tabla: str
    filas: list[dict]
    cursor: Optional[str] = None
    total_tablas: int
    tabla_numero: int


class EliminacionEntrada(Entrada):
    confirmacion: str = Field(max_length=40)


class EliminacionResponse(Salida):
    estado: Literal["borrando", "eliminada"]
    fase: str
