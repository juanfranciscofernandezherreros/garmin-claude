"""Identidad, rol y estado de cada cuenta (spec 0106, T016).

- `admitir()` es el puente de alta: con el rol garmin_puente (sin permiso sobre ninguna tabla) llama a
  garmin.admitir_identidad, que vincula el ID inmutable del proveedor con una cuenta interna exactamente una vez, bajo
  el interruptor de altas y el cupo. En producción la llama el BFF (app/_lib/identidades.mjs); aquí sirve a las pruebas
  y a las órdenes del PC. Ni correo, ni contraseña, ni token.
- `estado_de()` relee, con el rol de ejecución y el usuario de la petición, el estado y si es la cuenta propietaria:
  la Lambda lo comprueba en cada petición y no se fía solo del evento.
"""
from app.domain.errors import PlanError
from app.repositories import connection

RESULTADOS = frozenset({"existente", "creada", "no_verificada", "cerrada", "cupo", "suprimida"})


def admitir(sujeto, verificado):
    """(user_id | None, estado | None, propietario, resultado) del alta o del acceso de una identidad del proveedor."""
    con = connection._abrir()
    try:
        con.run("BEGIN")
        connection.asumir_rol(con, "garmin_puente")
        filas = con.run("SELECT user_id, estado, propietario, resultado FROM garmin.admitir_identidad(:s, :v)",
                        s=sujeto, v=bool(verificado))
        con.run("COMMIT")
    except PlanError:
        raise
    except Exception as e:
        try:
            con.run("ROLLBACK")
        except Exception:
            pass
        raise PlanError(f"no se puede comprobar la identidad ({type(e).__name__})") from None
    finally:
        con.close()
    user_id, estado, propietario, resultado = filas[0]
    if resultado not in RESULTADOS:
        raise PlanError("respuesta de identidad no reconocida")
    return user_id, estado, bool(propietario), resultado


def estado_de(con):
    """(estado de la identidad | None si no tiene, propietario) del usuario de la petición, leído con su contexto."""
    usuario = connection.usuario_actual(con)
    filas = con.run(
        "SELECT i.estado, EXISTS (SELECT 1 FROM garmin.users_roles ur JOIN garmin.roles r ON r.id = ur.role_id "
        "WHERE ur.user_id = u.id AND r.name = 'ROLE_OWNER') FROM garmin.users u "
        "LEFT JOIN garmin.identidades i ON i.user_id = u.id WHERE u.id = :u", u=usuario)
    if not filas:
        return None, False
    return filas[0][0], bool(filas[0][1])
