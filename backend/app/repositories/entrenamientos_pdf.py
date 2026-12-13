"""Importaciones de PDF y publicaciones (spec 0098). Toda consulta filtra por el usuario actual.

Aquí no llega el PDF ni su texto: solo la sesión estructurada y sus extractos de evidencia.
"""
import json
import uuid
from datetime import datetime, timezone

from app.repositories import connection

HORAS_IMPORTACION = 24
DIAS_PUBLICACION = 180
MINUTOS_EN_CURSO = 5  # una publicación «en_progreso» más vieja se quedó a medias (reinicio): su resultado no se sabe
LOTE = 100            # filas caducadas que se borran como mucho en cada llamada

_SESION = ("id, fecha, deporte, nombre, pasos, avisos, publicable, pagina_origen, fila_calendario, columna_dia, "
           "posicion, evidencias")


def _json(valor):
    return json.loads(valor) if isinstance(valor, str) else valor


def _sesion(f):
    return {"id": str(f[0]), "fecha": f[1].isoformat() if f[1] else None, "deporte": f[2], "nombre": f[3],
            "pasos": _json(f[4]), "avisos": _json(f[5]), "publicable": f[6], "pagina_origen": f[7],
            "fila_calendario": f[8], "columna_dia": f[9], "posicion": f[10], "evidencias": _json(f[11])}


def _con_usuario(accion):
    con = connection.conectar()
    try:
        return accion(con, connection.usuario_actual(con))
    finally:
        con.close()


def limpiar():
    """Borra, solo del usuario actual, las importaciones caducadas (y sus sesiones) y los estados ya terminados."""
    def accion(con, usuario):
        con.run("DELETE FROM garmin.importaciones_pdf WHERE user_id = :u AND id IN (SELECT id FROM "
                "garmin.importaciones_pdf WHERE user_id = :u AND expira_en <= now() LIMIT :n)", u=usuario, n=LOTE)
        con.run("DELETE FROM garmin.publicaciones_pdf WHERE user_id = :u AND idempotency_key IN (SELECT idempotency_key "
                "FROM garmin.publicaciones_pdf WHERE user_id = :u AND estado <> 'en_progreso' "
                "AND actualizado_en < now() - make_interval(days => :d) LIMIT :n)",
                u=usuario, d=DIAS_PUBLICACION, n=LOTE)
    _con_usuario(accion)


def guardar_importacion(sesiones):
    """Guarda la importación y sus sesiones en una transacción. Devuelve (id, caducidad en UTC)."""
    def accion(con, usuario):
        importacion = str(uuid.uuid4())
        con.run("START TRANSACTION")
        try:
            expira = con.run(
                "INSERT INTO garmin.importaciones_pdf (id, user_id, expira_en, estado) VALUES (CAST(:i AS UUID), :u, "
                "now() + make_interval(hours => :h), :e) RETURNING expira_en",
                i=importacion, u=usuario, h=HORAS_IMPORTACION, e="lista" if sesiones else "sin_sesiones")[0][0]
            for s in sesiones:
                con.run(
                    "INSERT INTO garmin.sesiones_pdf (id, importacion_id, user_id, posicion, fecha, deporte, "
                    "pagina_origen, fila_calendario, columna_dia, nombre, pasos, evidencias, avisos, publicable) "
                    "VALUES (CAST(:id AS UUID), CAST(:i AS UUID), :u, :po, CAST(:f AS DATE), :de, :pg, :fi, :co, :no, "
                    "CAST(:pa AS JSONB), CAST(:ev AS JSONB), CAST(:av AS JSONB), :pu)",
                    id=s["id"], i=importacion, u=usuario, po=s["posicion"], f=s["fecha"], de=s["deporte"],
                    pg=s["pagina_origen"], fi=s["fila_calendario"], co=s["columna_dia"], no=s["nombre"],
                    pa=json.dumps(s["pasos"], ensure_ascii=False), ev=json.dumps(s["evidencias"], ensure_ascii=False),
                    av=json.dumps(s["avisos"], ensure_ascii=False), pu=s["publicable"])
            con.run("COMMIT")
        except BaseException:
            con.run("ROLLBACK")
            raise
        return importacion, expira.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    return _con_usuario(accion)


def leer_sesion(importacion_id, sesion_id):
    """La sesión, o None si no es del usuario, no es de esa importación o ha caducado."""
    def accion(con, usuario):
        campos = ", ".join("s." + c for c in _SESION.split(", "))
        filas = con.run(
            f"SELECT {campos} FROM garmin.sesiones_pdf s JOIN garmin.importaciones_pdf i "
            "ON i.id = s.importacion_id AND i.user_id = s.user_id WHERE s.user_id = :u AND i.id = CAST(:i AS UUID) "
            "AND s.id = CAST(:s AS UUID) AND i.expira_en > now()", u=usuario, i=str(importacion_id), s=str(sesion_id))
        return _sesion(filas[0]) if filas else None
    return _con_usuario(accion)


def _publicacion(f, ahora=None):
    ahora = ahora or datetime.now(timezone.utc)
    return {"idempotency_key": str(f[0]), "sesion_id": str(f[1]), "estado": f[2], "garmin_workout_id": f[3],
            "fecha_programada": f[4].isoformat() if f[4] else None,
            "abandonada": f[2] == "en_progreso" and (ahora - f[5]).total_seconds() > MINUTOS_EN_CURSO * 60}


_PUBLICACION = "idempotency_key, sesion_id, estado, garmin_workout_id, fecha_programada, actualizado_en"


def buscar_publicacion(clave):
    def accion(con, usuario):
        filas = con.run(f"SELECT {_PUBLICACION} FROM garmin.publicaciones_pdf WHERE user_id = :u "
                        "AND idempotency_key = CAST(:k AS UUID)", u=usuario, k=str(clave))
        return _publicacion(filas[0]) if filas else None
    return _con_usuario(accion)


def reservar_publicacion(clave, sesion_id, fecha):
    """Apunta «en_progreso» antes de llamar a Garmin. False si ya existe la clave o la sesión ya tiene publicación."""
    def accion(con, usuario):
        return bool(con.run(
            "INSERT INTO garmin.publicaciones_pdf (idempotency_key, user_id, sesion_id, estado, fecha_programada) "
            "VALUES (CAST(:k AS UUID), :u, CAST(:s AS UUID), 'en_progreso', CAST(:f AS DATE)) "
            "ON CONFLICT DO NOTHING RETURNING estado", k=str(clave), u=usuario, s=str(sesion_id), f=str(fecha)))
    return _con_usuario(accion)


def guardar_identificador(clave, garmin_workout_id):
    """Nada más subir: si el programa se corta antes de programar, el identificador no se pierde."""
    def accion(con, usuario):
        con.run("UPDATE garmin.publicaciones_pdf SET garmin_workout_id = :w, actualizado_en = now() "
                "WHERE user_id = :u AND idempotency_key = CAST(:k AS UUID) AND estado = 'en_progreso'",
                w=str(garmin_workout_id), u=usuario, k=str(clave))
    _con_usuario(accion)


def reservar_programacion(clave):
    """Vuelve a «en_progreso» una sesión creada sin programar. False si otra petición se ha adelantado."""
    def accion(con, usuario):
        return bool(con.run(
            "UPDATE garmin.publicaciones_pdf SET estado = 'en_progreso', actualizado_en = now() WHERE user_id = :u "
            "AND idempotency_key = CAST(:k AS UUID) AND estado = 'creado_sin_programar' "
            "AND garmin_workout_id IS NOT NULL RETURNING estado", u=usuario, k=str(clave)))
    return _con_usuario(accion)


def marcar_publicacion(clave, estado, garmin_workout_id=None):
    """Solo avanza desde «en_progreso»: un resultado ya guardado no se cambia."""
    def accion(con, usuario):
        con.run("UPDATE garmin.publicaciones_pdf SET estado = :e, garmin_workout_id = coalesce(:w, garmin_workout_id), "
                "actualizado_en = now() WHERE user_id = :u AND idempotency_key = CAST(:k AS UUID) "
                "AND estado = 'en_progreso'",
                e=estado, w=None if garmin_workout_id is None else str(garmin_workout_id), u=usuario, k=str(clave))
    _con_usuario(accion)
