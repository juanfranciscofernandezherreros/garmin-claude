"""Borrador del plan propio (spec 0106, T029): garmin.plan_borradores, una fila por cuenta.

El contenido es parcial ({sección: {clave: datos}}) y nunca se crea con el plan de otra cuenta ni con valores por
defecto. Cada cambio lleva la versión que se leyó; si no coincide, Conflicto y no se escribe nada.
"""
import json

from app.domain.errors import Conflicto, NoExiste, PlanError
from app.repositories import connection


def _ejecutar(accion):
    con = connection.conectar()
    try:
        return accion(con, connection.usuario_actual(con))
    except (PlanError, Conflicto, NoExiste):
        raise
    except Exception as e:
        raise PlanError(f"no se puede usar el borrador ({type(e).__name__})") from None
    finally:
        con.close()


def leer():
    """{"version", "contenido"} del borrador propio. NoExiste si no hay."""
    def accion(con, u):
        filas = con.run("SELECT version, contenido FROM garmin.plan_borradores WHERE user_id = :u", u=u)
        if not filas:
            raise NoExiste("Todavía no hay borrador.")
        return {"version": filas[0][0], "contenido": filas[0][1]}
    return _ejecutar(accion)


def poner(seccion, clave, datos, version_esperada):
    """Crea o cambia una entrada. `version_esperada` 0 para empezar un borrador que no existe."""
    def accion(con, u):
        con.run("BEGIN")
        filas = con.run("SELECT version, contenido FROM garmin.plan_borradores WHERE user_id = :u FOR UPDATE", u=u)
        actual, contenido = (filas[0][0], filas[0][1]) if filas else (0, {})
        if actual != version_esperada:
            con.run("ROLLBACK")
            raise Conflicto("El borrador ha cambiado desde que se leyó: vuelve a cargarlo.")
        contenido = {**contenido, seccion: {**contenido.get(seccion, {}), clave: datos}}
        texto = json.dumps(contenido, ensure_ascii=False)
        if filas:
            con.run("UPDATE garmin.plan_borradores SET contenido = CAST(:c AS JSONB), version = version + 1, "
                    "actualizado = now() WHERE user_id = :u", u=u, c=texto)
        else:
            con.run("INSERT INTO garmin.plan_borradores (user_id, contenido) VALUES (:u, CAST(:c AS JSONB))", u=u, c=texto)
        con.run("COMMIT")
        return {"version": actual + 1, "contenido": contenido}
    return _ejecutar(accion)


def quitar(seccion, clave, version_esperada):
    """Quita una entrada del borrador."""
    def accion(con, u):
        con.run("BEGIN")
        filas = con.run("SELECT version, contenido FROM garmin.plan_borradores WHERE user_id = :u FOR UPDATE", u=u)
        if not filas or clave not in filas[0][1].get(seccion, {}):
            con.run("ROLLBACK")
            raise NoExiste("Esa entrada del borrador no existe.")
        if filas[0][0] != version_esperada:
            con.run("ROLLBACK")
            raise Conflicto("El borrador ha cambiado desde que se leyó: vuelve a cargarlo.")
        contenido = dict(filas[0][1])
        contenido[seccion] = {k: v for k, v in contenido[seccion].items() if k != clave}
        if not contenido[seccion]:
            del contenido[seccion]
        con.run("UPDATE garmin.plan_borradores SET contenido = CAST(:c AS JSONB), version = version + 1, "
                "actualizado = now() WHERE user_id = :u", u=u, c=json.dumps(contenido, ensure_ascii=False))
        con.run("COMMIT")
        return {"version": version_esperada + 1, "contenido": contenido}
    return _ejecutar(accion)


def borrar(version_esperada, con=None):
    """Borra el borrador entero (no toca el plan publicado)."""
    def accion(con, u):
        filas = con.run("DELETE FROM garmin.plan_borradores WHERE user_id = :u AND version = :v RETURNING 1",
                        u=u, v=version_esperada)
        if not filas:
            if con.run("SELECT 1 FROM garmin.plan_borradores WHERE user_id = :u", u=u):
                raise Conflicto("El borrador ha cambiado desde que se leyó: vuelve a cargarlo.")
            raise NoExiste("Todavía no hay borrador.")
        return {"borrado": True}
    return _ejecutar(accion)
