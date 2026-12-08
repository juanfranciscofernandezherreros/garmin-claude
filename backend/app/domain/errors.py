"""Errores del dominio (spec 0089). Sus mensajes se pueden enseñar: nunca llevan la cadena de conexión."""


class ErrorLectura(Exception):
    """No se puede leer o escribir en la base."""


class ErrorDashboard(Exception):
    """No se pueden construir los datos del dashboard."""


class ReglaIncumplida(Exception):
    """Dato que no cumple una regla del producto (límites, fechas)."""


class NoExiste(Exception):
    """El recurso pedido no existe o no es del usuario."""
