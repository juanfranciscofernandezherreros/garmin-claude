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
    """Borra, solo del usuario actual, lo caducado de la importación. No toca las sesiones del plan (spec 0099): de
    garmin.plan_sesiones solo salen los intentos fallidos antiguos, y las operaciones sin resolver se conservan."""
    def accion(con, usuario):
        con.run("DELETE FROM garmin.importaciones_pdf WHERE user_id = :u AND id IN (SELECT id FROM "
                "garmin.importaciones_pdf WHERE user_id = :u AND expira_en <= now() LIMIT :n)", u=usuario, n=LOTE)
        con.run("DELETE FROM garmin.publicaciones_pdf WHERE user_id = :u AND idempotency_key IN (SELECT idempotency_key "
                "FROM garmin.publicaciones_pdf WHERE user_id = :u AND estado IN ('programado', 'fallido') "
                "AND actualizado_en < now() - make_interval(days => :d) LIMIT :n)",
                u=usuario, d=DIAS_PUBLICACION, n=LOTE)
        con.run("DELETE FROM garmin.plan_sesiones WHERE user_id = :u AND id IN (SELECT id FROM garmin.plan_sesiones "
                "WHERE user_id = :u AND estado = 'fallido' AND actualizado < now() - make_interval(days => :d) "
                "LIMIT :n)", u=usuario, d=DIAS_PUBLICACION, n=LOTE)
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


def _abandonada(estado, actualizado, ahora=None):
    ahora = ahora or datetime.now(timezone.utc)
    return estado == "en_progreso" and (ahora - actualizado).total_seconds() > MINUTOS_EN_CURSO * 60


def _duradera(f):
    contenido = _json(f[6])
    return {"idempotency_key": str(f[0]), "sesion_id": str(f[1]), "estado": f[2], "garmin_workout_id": f[3],
            "fecha_programada": f[4].isoformat(), "abandonada": _abandonada(f[2], f[5]), "contenido": contenido,
            "fase": f[7], "con_id": bool(f[3]), "id_sesion_plan": str(f[8])}


def _temporal(f):
    """Una publicación anterior a la 0099: sin fase, sin contenido y sin entrada en el plan."""
    return {"idempotency_key": str(f[0]), "sesion_id": str(f[1]), "estado": f[2], "garmin_workout_id": f[3],
            "fecha_programada": f[4].isoformat() if f[4] else None, "abandonada": _abandonada(f[2], f[5]),
            "contenido": None, "fase": None, "con_id": bool(f[3]), "id_sesion_plan": None}


_PUBLICACION = "idempotency_key, sesion_id, estado, garmin_workout_id, fecha_programada, actualizado_en"
_DURADERA = "clave, origen_id, estado, garmin_id, fecha, actualizado, contenido, fase, id"


def _en_transaccion(con, accion):
    con.run("START TRANSACTION")
    try:
        resultado = accion()
        con.run("COMMIT" if resultado else "ROLLBACK")
        return resultado
    except BaseException:
        con.run("ROLLBACK")
        raise


def buscar_publicacion(clave):
    """La entrada duradera manda; si no la hay, la publicación temporal anterior."""
    def accion(con, usuario):
        filas = con.run(f"SELECT {_DURADERA} FROM garmin.plan_sesiones WHERE user_id = :u AND clave = CAST(:k AS UUID)",
                        u=usuario, k=str(clave))
        if filas:
            return _duradera(filas[0])
        filas = con.run(f"SELECT {_PUBLICACION} FROM garmin.publicaciones_pdf WHERE user_id = :u "
                        "AND idempotency_key = CAST(:k AS UUID)", u=usuario, k=str(clave))
        return _temporal(filas[0]) if filas else None
    return _con_usuario(accion)


def listar_pendientes():
    """Lo que sigue sin resolver o sin programar, lo más reciente primero. Solo lee."""
    def accion(con, usuario):
        estados = "('en_progreso', 'creado_sin_programar', 'resultado_desconocido')"
        duraderas = [_duradera(f) for f in con.run(
            f"SELECT {_DURADERA} FROM garmin.plan_sesiones WHERE user_id = :u AND estado IN {estados} "
            "ORDER BY creado_en DESC, id", u=usuario)]
        campos = ", ".join("p." + c for c in _PUBLICACION.split(", "))
        anteriores = [_temporal(f) for f in con.run(
            f"SELECT {campos} FROM garmin.publicaciones_pdf p WHERE p.user_id = :u AND p.estado IN {estados} "
            "AND NOT EXISTS (SELECT 1 FROM garmin.plan_sesiones s WHERE s.user_id = p.user_id "
            "AND s.clave = p.idempotency_key) ORDER BY p.creado_en DESC", u=usuario)]
        return duraderas + anteriores
    return _con_usuario(accion)


def reservar_publicacion(clave, sesion_id, fecha, contenido):
    """Apunta «en_progreso» y la versión definitiva, en una transacción, antes de llamar a Garmin. False si ya existe
    la clave o la sesión ya tiene publicación: entonces no se escribe nada."""
    def accion(con, usuario):
        def reservar():
            if not con.run(
                    "INSERT INTO garmin.publicaciones_pdf (idempotency_key, user_id, sesion_id, estado, fecha_programada) "
                    "VALUES (CAST(:k AS UUID), :u, CAST(:s AS UUID), 'en_progreso', CAST(:f AS DATE)) "
                    "ON CONFLICT DO NOTHING RETURNING estado", k=str(clave), u=usuario, s=str(sesion_id), f=str(fecha)):
                return False
            return bool(con.run(
                "INSERT INTO garmin.plan_sesiones (id, user_id, clave, origen_id, fecha, contenido, estado, fase) "
                "VALUES (CAST(:i AS UUID), :u, CAST(:k AS UUID), CAST(:s AS UUID), CAST(:f AS DATE), CAST(:c AS JSONB), "
                "'en_progreso', 'reservada') ON CONFLICT DO NOTHING RETURNING estado", i=str(uuid.uuid4()), u=usuario,
                k=str(clave), s=str(sesion_id), f=str(fecha), c=json.dumps(contenido, ensure_ascii=False)))
        return _en_transaccion(con, reservar)
    return _con_usuario(accion)


def _transicion(clave, estado, fase, garmin_workout_id, desde):
    """Cambia la entrada duradera y la temporal a la vez, solo desde `desde` = (estado, fase o None). False si ya no
    estaba así. Una publicación anterior a la 0099 no tiene entrada duradera: la gana al quedar programada (FR-013) o al
    intentar programarla, para que un resultado incierto no se vuelva a ofrecer como reintento."""
    identificador = None if garmin_workout_id is None else str(garmin_workout_id)

    def accion(con, usuario):
        def cambiar():
            duradera = bool(con.run("SELECT 1 FROM garmin.plan_sesiones WHERE user_id = :u AND clave = CAST(:k AS UUID)",
                                    u=usuario, k=str(clave)))
            if duradera:
                if not con.run(
                        "UPDATE garmin.plan_sesiones SET estado = coalesce(CAST(:e AS TEXT), estado), "
                        "fase = coalesce(CAST(:fa AS TEXT), fase), garmin_id = coalesce(CAST(:w AS TEXT), garmin_id), "
                        "actualizado = now() WHERE user_id = :u AND clave = CAST(:k AS UUID) AND estado = :de "
                        "AND (CAST(:df AS TEXT) IS NULL OR fase = CAST(:df AS TEXT)) RETURNING estado",
                        e=estado, fa=fase, w=identificador, u=usuario, k=str(clave), de=desde[0], df=desde[1]):
                    return False
            temporal = con.run(
                "UPDATE garmin.publicaciones_pdf SET estado = coalesce(CAST(:e AS TEXT), estado), "
                "garmin_workout_id = coalesce(CAST(:w AS TEXT), garmin_workout_id), actualizado_en = now() "
                "WHERE user_id = :u AND idempotency_key = CAST(:k AS UUID) AND estado = :de RETURNING estado",
                e=estado, w=identificador, u=usuario, k=str(clave), de=desde[0])
            if duradera:
                return True
            if temporal and (estado == "programado" or fase == "programando"):
                con.run(
                    "INSERT INTO garmin.plan_sesiones (id, user_id, clave, origen_id, fecha, estado, fase, garmin_id, "
                    "creado_en) SELECT CAST(:i AS UUID), user_id, idempotency_key, sesion_id, fecha_programada, estado, "
                    "CAST(:fa AS TEXT), garmin_workout_id, creado_en FROM garmin.publicaciones_pdf WHERE user_id = :u "
                    "AND idempotency_key = CAST(:k AS UUID) AND fecha_programada IS NOT NULL "
                    "AND garmin_workout_id IS NOT NULL ON CONFLICT DO NOTHING",
                    i=str(uuid.uuid4()), u=usuario, k=str(clave), fa=fase)
            return bool(temporal)
        return _en_transaccion(con, cambiar)
    return _con_usuario(accion)


def marcar_fase(clave, fase):
    """Apunta la fase antes de cada llamada a Garmin. False si la operación ya no está en curso: no se envía."""
    return _transicion(clave, None, fase, None, ("en_progreso", None))


def guardar_identificador(clave, garmin_workout_id):
    """Nada más subir: si el programa se corta antes de programar, el identificador no se pierde."""
    return _transicion(clave, None, "creada", garmin_workout_id, ("en_progreso", None))


def reservar_programacion(clave):
    """Vuelve a «en_progreso» una sesión creada sin programar. False si otra petición se ha adelantado o si no consta
    que la programación faltara."""
    previa = buscar_publicacion(clave)
    if not previa or not previa["garmin_workout_id"]:
        return False
    desde = ("creado_sin_programar", "creada" if previa["id_sesion_plan"] else None)
    return _transicion(clave, "en_progreso", "creada", None, desde)


def marcar_publicacion(clave, estado, garmin_workout_id=None, fase="resuelta"):
    """Solo avanza desde «en_progreso»: un resultado ya guardado no se cambia."""
    return _transicion(clave, estado, fase, garmin_workout_id, ("en_progreso", None))
