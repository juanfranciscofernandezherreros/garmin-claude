"""El plan en la base (spec 0089, T014 y T029): lo que hacía plan_bd.py. El historial lo escribe la base sola."""
import json
from datetime import datetime, timezone

from app.domain import plan_formato as formato, plan_validacion
from app.domain.calculations.publicacion import situacion
from app.domain.errors import Conflicto, NoExiste, PlanAusente, PlanError, PlanInvalido
from app.repositories import connection, plan_codigo
from app.repositories.entrenamientos_pdf import MINUTOS_EN_CURSO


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


def leer_sesiones():
    """Sesiones publicadas que el plan enseña (spec 0099), por fecha y orden de incorporación. estado: «programado»
    o lo que queda sin confirmar («creado_sin_programar», «programacion_incierta», «resultado_desconocido»). No salen
    la clave de publicación ni el identificador de Garmin."""
    con = connection.conectar()
    try:
        filas = con.run(
            "SELECT id, fecha, contenido, estado, fase, garmin_id IS NOT NULL, actualizado "
            "FROM garmin.plan_sesiones "
            "WHERE user_id = :u AND estado <> 'fallido' "
            "ORDER BY fecha, creado_en, id", u=connection.usuario_actual(con))
    except PlanError:
        raise
    except Exception as e:
        raise PlanError(f"no se pueden leer las sesiones del plan ({type(e).__name__})") from None
    finally:
        con.close()
    ahora, sesiones = datetime.now(timezone.utc), []
    for identificador, fecha, contenido, estado, fase, con_id, actualizado in filas:
        abandonada = (ahora - actualizado).total_seconds() > MINUTOS_EN_CURSO * 60
        estado, fase = situacion({"estado": estado, "fase": fase, "abandonada": abandonada, "con_id": con_id})
        if estado == "creado_sin_programar" and fase == "programando":
            estado = "programacion_incierta"
        if estado not in ("programado", "creado_sin_programar", "programacion_incierta", "resultado_desconocido"):
            continue
        contenido = json.loads(contenido) if isinstance(contenido, str) else contenido
        sesiones.append({"id": str(identificador), "fecha": fecha.isoformat(), "estado": estado,
                         "nombre": contenido["nombre"] if contenido else None,
                         "deporte": (contenido or {}).get("deporte", "carrera"),
                         "pasos": contenido["pasos"] if contenido else None})
    return sesiones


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
        # Bloqueo hasta el COMMIT: dos cambios a la vez no pueden validarse sobre un plan que ya no existe. Por usuario
        # (spec 0106): el plan de una cuenta no espera al de otra
        con.run("BEGIN")
        con.run("SELECT pg_advisory_xact_lock(hashtextextended('garmin.plan:' || CAST(:u AS TEXT), 0))", u=usuario)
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


def publicar_borrador(version_borrador, version_plan_esperada, version_de, validar=es_valido):
    """Spec 0106 (T029): convierte el borrador propio en el plan publicado, en una transacción y solo tras confirmarlo.

    El borrador tiene que tener la versión leída; el plan, la esperada (None si no hay). Se monta y se valida entero
    como cualquier plan; si falta algo o tiene errores, PlanInvalido y no se escribe nada. Las filas anteriores del
    plan pasan al historial (disparador) y el borrador se borra. No escribe en Garmin. Devuelve el plan nuevo."""
    con = connection.conectar()
    try:
        usuario = connection.usuario_actual(con)
        con.run("BEGIN")
        con.run("SELECT pg_advisory_xact_lock(hashtextextended('garmin.plan:' || CAST(:u AS TEXT), 0))", u=usuario)
        filas = con.run("SELECT version, contenido FROM garmin.plan_borradores WHERE user_id = :u FOR UPDATE", u=usuario)
        if not filas:
            raise NoExiste("Todavía no hay borrador.")
        if filas[0][0] != version_borrador:
            raise Conflicto("El borrador ha cambiado desde que se leyó: vuelve a cargarlo.")
        try:
            actual = leer_remoto(con, usuario)
        except PlanAusente:
            actual = None
        if (None if actual is None else version_de(actual)) != version_plan_esperada:
            raise Conflicto("El plan ha cambiado desde que se leyó: vuelve a cargarlo.")
        nuevas = [(s, c, d) for s, claves in filas[0][1].items() for c, d in claves.items()]
        try:
            plan = formato.montar(nuevas)
        except PlanAusente:
            raise PlanInvalido("el borrador está vacío: no se ha publicado nada") from None
        except PlanError as e:
            raise PlanInvalido(f"el borrador no está completo ({e}): no se ha publicado nada") from None
        if not validar(plan):
            raise PlanInvalido("el borrador tiene errores de formato: no se ha publicado nada")
        con.run("DELETE FROM garmin.plan WHERE user_id = :u", u=usuario)
        for s, c, d in nuevas:
            con.run("INSERT INTO garmin.plan (user_id, seccion, clave, datos) VALUES (:u, :s, :c, CAST(:d AS jsonb))",
                    u=usuario, s=s, c=c, d=json.dumps(d, ensure_ascii=False))
        con.run("DELETE FROM garmin.plan_borradores WHERE user_id = :u", u=usuario)
        con.run("COMMIT")
        return plan
    except (PlanError, Conflicto, NoExiste):
        raise
    except Exception as e:
        raise PlanError(f"no se ha podido publicar ({type(e).__name__}): no se ha escrito nada") from None
    finally:
        con.close()  # sin COMMIT se deshace
