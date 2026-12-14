"""Los entrenamientos del calendario de Garmin como sesiones del plan (spec 0100).

Toda consulta filtra por el usuario actual. La base queda como Garmin desde el día de inicio: se crea lo que falta, se
pone al día lo que ha cambiado y se borra lo futuro que ya no está allí. Lo de hoy y lo ya pasado no se borra nunca.
"""
import json
import uuid

from app.domain.calculations.publicacion import huella
from app.domain.errors import PlanError
from app.repositories import connection


def reflejar(desde, hasta, sesiones, borrar=True):
    """En una transacción. sesiones: [{garmin_id, fecha, nombre, deporte, pasos}]. Devuelve los recuentos.

    Las publicaciones sin terminar (estado distinto de «programado») no se tocan ni se duplican."""
    con = connection.conectar()
    try:
        usuario = connection.usuario_actual(con)
        con.run("START TRANSACTION")
        try:
            cuenta = _reflejar(con, usuario, desde, hasta, sesiones, borrar)
            con.run("COMMIT")
            return cuenta
        except BaseException:
            con.run("ROLLBACK")
            raise
    except PlanError:
        raise
    except Exception as e:
        raise PlanError(f"no se puede guardar el plan ({type(e).__name__}); ¿falta una migración?") from None
    finally:
        con.close()


def _reflejar(con, usuario, desde, hasta, sesiones, borrar):
    previas = {}
    for i, g, fecha, contenido, estado in con.run(
            "SELECT id, garmin_id, fecha, contenido, estado FROM garmin.plan_sesiones WHERE user_id = :u "
            "AND estado <> 'fallido' AND fecha BETWEEN CAST(:d AS DATE) AND CAST(:h AS DATE) FOR UPDATE",
            u=usuario, d=desde, h=hasta):
        contenido = json.loads(contenido) if isinstance(contenido, str) else contenido
        previas.setdefault((g, fecha.isoformat()), []).append((str(i), contenido, estado))
    cuenta = {"creadas": 0, "actualizadas": 0, "borradas": 0}
    vistas = set()
    for s in sesiones:
        clave = (s["garmin_id"], s["fecha"])
        if clave in vistas:
            continue
        vistas.add(clave)
        contenido = {"nombre": s["nombre"], "deporte": s["deporte"], "pasos": s["pasos"]}
        if clave not in previas:
            _crear(con, usuario, s, contenido)
            cuenta["creadas"] += 1
            continue
        identificador, anterior, estado = previas[clave][0]
        if anterior and not contenido["pasos"]:  # Garmin no entrega los pasos: se conservan los que había
            contenido["pasos"] = anterior["pasos"]
        if estado == "programado" and anterior != contenido:
            con.run("UPDATE garmin.plan_sesiones SET contenido = CAST(:c AS JSONB), huella = NULL, "
                    "actualizado = now() WHERE user_id = :u AND id = CAST(:i AS UUID)",
                    c=json.dumps(contenido, ensure_ascii=False), u=usuario, i=identificador)
            cuenta["actualizadas"] += 1
    if borrar:
        for clave, filas in previas.items():
            for identificador, _, estado in filas:
                if clave[1] > desde and clave not in vistas and estado == "programado":
                    con.run("DELETE FROM garmin.plan_sesiones WHERE user_id = :u AND id = CAST(:i AS UUID)",
                            u=usuario, i=identificador)
                    cuenta["borradas"] += 1
    return cuenta


def _crear(con, usuario, s, contenido):
    """Con huella, para que Entrenamientos no vuelva a subir la misma sesión; si otra igual ya la tiene, sin ella."""
    for marca in (huella(contenido) if contenido["pasos"] else None, None):
        if con.run(
                "INSERT INTO garmin.plan_sesiones (id, user_id, clave, origen_id, fecha, contenido, estado, fase, "
                "garmin_id, huella) VALUES (CAST(:i AS UUID), :u, CAST(:k AS UUID), CAST(:o AS UUID), "
                "CAST(:f AS DATE), CAST(:c AS JSONB), 'programado', 'resuelta', :g, CAST(:h AS TEXT)) "
                "ON CONFLICT DO NOTHING RETURNING id",
                i=str(uuid.uuid4()), u=usuario, k=str(uuid.uuid4()), o=str(uuid.uuid4()), f=s["fecha"],
                c=json.dumps(contenido, ensure_ascii=False), g=s["garmin_id"], h=marca):
            return
    raise PlanError("no se ha podido guardar un entrenamiento de Garmin")
