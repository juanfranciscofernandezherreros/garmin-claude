"""Cuotas y admisión de invocaciones (spec 0106, T042 y T044).

Las reservas las hace el BFF (app/_lib/cuotas.mjs) con el rol garmin_puente antes de invocar la Lambda. Aquí: la
comprobación defensiva de la Lambda (operaciones públicas abiertas y evidencia de coste vigente) con el rol de
ejecución, y las mismas reservas con el rol del puente para las pruebas y para el operador.
"""
import json

from app.domain.errors import PlanError
from app.repositories import connection


def operaciones_publicas_abiertas(con):
    """True si una cuenta ordinaria puede usar la Lambda ahora (la decisión es de la base; si falla, False)."""
    try:
        filas = con.run("SELECT garmin.operaciones_publicas_abiertas()")
    except Exception:  # noqa: BLE001 — sin respuesta, cerrado
        return False
    return bool(filas and filas[0][0] is True)


def _como_puente(sql, **parametros):
    con = connection._abrir()
    try:
        con.run("BEGIN")
        connection.asumir_rol(con, "garmin_puente")
        filas = con.run(sql, **parametros)
        con.run("COMMIT")
        return filas
    except Exception as e:
        try:
            con.run("ROLLBACK")
        except Exception:
            pass
        raise PlanError(f"no se puede reservar la cuota ({type(e).__name__})") from None
    finally:
        con.close()


def reservar_invocacion(usuario, propietario):
    """(resultado, periodo): 'ok', 'cerrado', 'sin_evidencia' o 'cupo'."""
    return tuple(_como_puente("SELECT resultado, periodo FROM garmin.reservar_invocacion(:u, :p)",
                              u=int(usuario), p=bool(propietario))[0])


def liberar_invocacion(usuario, periodo):
    _como_puente("SELECT garmin.liberar_invocacion(:u, :p)", u=int(usuario), p=periodo)


def reservar_intento(accion, clave):
    return bool(_como_puente("SELECT garmin.reservar_intento(:a, :c)", a=accion, c=clave)[0][0])


def configurar(**limites):
    """Solo para el operador y las pruebas: cambia los límites (con el rol de la conexión, no el del puente)."""
    con = connection._abrir()
    try:
        con.run("UPDATE garmin.admision_cuenta SET limites = limites || CAST(:l AS JSONB), version = version + 1, "
                "actualizado = now()", l=json.dumps(limites))
    finally:
        con.close()
