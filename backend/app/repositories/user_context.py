"""Contexto del usuario activo (spec 0089, T008; spec 0106, T014).

La identidad de la petición vive en app/domain/identidad.py. Sin petición en curso (en el PC), sigue el usuario de la
configuración (GARMIN_USUARIO o el único); en la nube no hay esa salida (connection.usuario_actual).
"""
from app.domain.entities import ContextoUsuario
from app.domain.identidad import Identidad, fijar, identidad_peticion, restablecer  # noqa: F401
from app.repositories import connection


def contexto_actual(con):
    return ContextoUsuario(user_id=str(connection.usuario_actual(con)))
