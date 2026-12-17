"""Errores del dominio (spec 0089). Sus mensajes se pueden enseñar: nunca llevan la cadena de conexión."""


class ErrorLectura(Exception):
    """No se puede leer o escribir en la base."""


class ErrorDashboard(Exception):
    """No se pueden construir los datos del dashboard."""


class ReglaIncumplida(Exception):
    """Dato que no cumple una regla del producto (límites, fechas)."""


class NoExiste(Exception):
    """El recurso pedido no existe o no es del usuario."""


class PlanError(ErrorLectura):
    """Fallo de la base o del plan que se puede enseñar al usuario (lo que plan_bd y datos_bd llaman así)."""


class PlanAusente(PlanError):
    """La cuenta no tiene plan publicado (spec 0106): no es un error de formato ni de la base."""


class PlanInvalido(ReglaIncumplida, PlanError):
    """Un cambio que el plan no admite: no se escribe nada."""


class ErrorSincronizacion(Exception):
    """No se ha podido sincronizar. El mensaje es fijo: nunca la salida de Garmin ni de la base."""


class Conflicto(Exception):
    """El recurso ha cambiado desde que se leyó: no se escribe nada."""
