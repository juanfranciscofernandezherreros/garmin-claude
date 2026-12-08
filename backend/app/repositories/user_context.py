"""Contexto del usuario activo (spec 0089, T008): el mismo criterio que plan_bd.usuario_actual()."""
from app.domain.entities import ContextoUsuario


def contexto_actual(con):
    import plan_bd
    return ContextoUsuario(user_id=str(plan_bd.usuario_actual(con)))
