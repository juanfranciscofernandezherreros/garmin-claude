"""Perfil, privacidad y ciclo de vida de la cuenta propia (spec 0106, T031 y T049–T051).

Todo con el usuario de la petición y su contexto (rol de ejecución y RLS): nunca se lee ni se toca otra cuenta. Sin
correo, contraseña ni token: eso es del proveedor.
"""
import json

from app.domain.errors import PlanError
from app.repositories import connection


def _ejecutar(accion):
    con = connection.conectar()
    try:
        return accion(con, connection.usuario_actual(con))
    except PlanError:
        raise
    except Exception as e:
        raise PlanError(f"no se puede leer la cuenta ({type(e).__name__})") from None
    finally:
        con.close()


def leer():
    """{"nombre_visible", "preferencias", "estado", "propietario", "privacidad": {finalidad: {...}}} de la cuenta."""
    def accion(con, u):
        con.run("BEGIN READ ONLY")
        perfil = con.run("SELECT nombre_visible, preferencias FROM garmin.perfil_cuenta WHERE user_id = :u", u=u)
        estado = con.run(
            "SELECT i.estado, EXISTS (SELECT 1 FROM garmin.users_roles ur JOIN garmin.roles r ON r.id = ur.role_id "
            "WHERE ur.user_id = u.id AND r.name = 'ROLE_OWNER') FROM garmin.users u "
            "LEFT JOIN garmin.identidades i ON i.user_id = u.id WHERE u.id = :u", u=u)
        privacidad = con.run(
            "SELECT DISTINCT ON (finalidad) finalidad, accion, version_aviso, fecha FROM garmin.privacidad_cuenta "
            "WHERE user_id = :u ORDER BY finalidad, fecha DESC, id DESC", u=u)
        con.run("COMMIT")
        nombre, preferencias = perfil[0] if perfil else (None, {})
        return {"nombre_visible": nombre, "preferencias": preferencias or {},
                "estado": (estado[0][0] if estado else None) or "activo",
                "propietario": bool(estado and estado[0][1]),
                "privacidad": {f: {"aceptada": a == "aceptacion", "version_aviso": v, "fecha": fecha.isoformat()}
                               for f, a, v, fecha in privacidad}}
    return _ejecutar(accion)


def cambiar_perfil(nombre_visible=None, preferencias=None, quitar_nombre=False):
    """Crea o cambia el perfil propio. Solo nombre visible y preferencias de presentación."""
    def accion(con, u):
        con.run("INSERT INTO garmin.perfil_cuenta (user_id) VALUES (:u) ON CONFLICT (user_id) DO NOTHING", u=u)
        if nombre_visible is not None or quitar_nombre:
            con.run("UPDATE garmin.perfil_cuenta SET nombre_visible = :n, actualizado = now() WHERE user_id = :u",
                    u=u, n=None if quitar_nombre else nombre_visible.strip())
        if preferencias is not None:
            con.run("UPDATE garmin.perfil_cuenta SET preferencias = CAST(:p AS JSONB), actualizado = now() "
                    "WHERE user_id = :u", u=u, p=json.dumps(preferencias, ensure_ascii=False))
    _ejecutar(accion)
    return leer()


def registrar_privacidad(finalidad, aceptada, version_aviso):
    """Apunta una aceptación o una retirada (la última de cada finalidad es la que vale)."""
    def accion(con, u):
        con.run("INSERT INTO garmin.privacidad_cuenta (user_id, version_aviso, accion, finalidad) "
                "VALUES (:u, :v, :a, :f)", u=u, v=version_aviso, a="aceptacion" if aceptada else "retirada", f=finalidad)
    _ejecutar(accion)
    return leer()
