"""El plan en la base (spec 0089, T014 y T029): lo que hacía plan_bd.py. El historial lo escribe la base sola."""
import json

from app.domain import plan_formato as formato, plan_validacion
from app.domain.errors import Conflicto, NoExiste, PlanError, PlanInvalido
from app.repositories import connection, plan_codigo


def leer_remoto(con, usuario):
    return formato.montar(con.run("SELECT seccion, clave, datos FROM garmin.plan WHERE user_id = :u", u=usuario))


def leer():
    """El plan de la base."""
    con = connection.conectar()
    try:
        return leer_remoto(con, connection.usuario_actual(con))
    except PlanError:
        raise
    except Exception as e:
        raise PlanError(f"no se puede leer el plan ({type(e).__name__})") from None
    finally:
        con.close()


def resolver(plan):
    """Rellena los huecos del objetivo."""
    return formato.resolver(plan)


def errores_del_plan(plan):
    """El formato del plan (spec 0010): los errores y avisos, sin escribir nada por la salida estándar (spec 0096, P3-B)."""
    ref = plan_codigo.leer()
    return plan_validacion.validar(plan, ref.tipos, ref.ts, ref.tf, ref.origen)


def es_valido(plan):
    return not errores_del_plan(plan).errores


def cambiar(seccion, clave, datos=None, borrar=False, validar=es_valido, antes=None):
    """Valida el plan entero y escribe una entrada. `antes(plan_actual)` puede impedirlo (control de versión).
    Devuelve el plan que queda."""
    con = connection.conectar()
    try:
        usuario = connection.usuario_actual(con)
        # Bloqueo hasta el COMMIT: dos cambios a la vez no pueden validarse sobre un plan que ya no existe
        con.run("BEGIN")
        con.run("LOCK TABLE garmin.plan IN EXCLUSIVE MODE")
        actual = leer_remoto(con, usuario)
        if antes:
            antes(actual)
        nuevo = formato.aplicar(actual, seccion, clave, datos, borrar)
        if not validar(nuevo):
            con.run("ROLLBACK")
            raise PlanInvalido("el cambio deja el plan con errores de formato: no se ha escrito nada")
        if borrar:
            con.run("DELETE FROM garmin.plan WHERE user_id = :u AND seccion = :s AND clave = :c",
                    u=usuario, s=seccion, c=clave)
        else:
            con.run("INSERT INTO garmin.plan (user_id, seccion, clave, datos) VALUES (:u, :s, :c, CAST(:d AS jsonb)) "
                    "ON CONFLICT (user_id, seccion, clave) DO UPDATE SET datos = EXCLUDED.datos, actualizado = now() "
                    "WHERE garmin.plan.datos IS DISTINCT FROM EXCLUDED.datos",
                    u=usuario, s=seccion, c=clave, d=json.dumps(datos, ensure_ascii=False))
        con.run("COMMIT")
        return nuevo
    except (PlanError, Conflicto, NoExiste):
        raise
    except Exception as e:
        raise PlanError(f"no se ha podido guardar ({type(e).__name__}): no se ha escrito nada") from None
    finally:
        con.close()  # cerrar sin COMMIT deshace la transacción
