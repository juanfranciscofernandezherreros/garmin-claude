"""Contexto del usuario activo (spec 0089, T008): el mismo criterio que connection.usuario_actual()."""
from app.domain.entities import ContextoUsuario
from app.repositories import connection


def contexto_actual(con):
    return ContextoUsuario(user_id=str(connection.usuario_actual(con)))
