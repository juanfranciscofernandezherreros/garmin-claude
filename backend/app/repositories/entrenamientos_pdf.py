"""Importaciones de PDF y publicaciones (spec 0098). Toda consulta filtra por el usuario actual.

Aquí no llega el PDF ni su texto: solo la sesión estructurada y sus extractos de evidencia.
"""
import json
import uuid
from datetime import datetime, timezone

from app.domain.calculations.publicacion import fase_anterior, huella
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
    return {"idempotency_key": str(f[0]), "sesion_id": str(f[1]), "estado": f[2], "garmin_workout_id": f[3],
            "fecha_programada": f[4].isoformat(), "abandonada": _abandonada(f[2], f[5]), "contenido": _json(f[6]),
            "fase": f[7], "con_id": bool(f[3]), "id_sesion_plan": str(f[8]), "intento": f[9]}


def _temporal(f):
    """Una publicación sin entrada duradera (anterior a la migración): se puede consultar, pero no avanza."""
    return {"idempotency_key": str(f[0]), "sesion_id": str(f[1]), "estado": f[2], "garmin_workout_id": f[3],
            "fecha_programada": f[4].isoformat() if f[4] else None, "abandonada": _abandonada(f[2], f[5]),
            "contenido": None, "fase": fase_anterior(f[2], bool(f[3])), "con_id": bool(f[3]), "id_sesion_plan": None,
            "intento": 0}


_PUBLICACION = "idempotency_key, sesion_id, estado, garmin_workout_id, fecha_programada, actualizado_en"
_DURADERA = "clave, origen_id, estado, garmin_id, fecha, actualizado, contenido, fase, id, intento"


def _en_transaccion(con, accion):
    """Confirma si la acción devuelve algo distinto de None o False; si no, lo deshace todo."""
    con.run("START TRANSACTION")
    try:
        resultado = accion()
        con.run("ROLLBACK" if resultado is None or resultado is False else "COMMIT")
        return resultado
    except BaseException:
        con.run("ROLLBACK")
        raise


def _repetida(con, usuario, clave):
    """Si hay otra entrada no fallida con la misma fecha y el mismo contenido que la de esa clave. Se calcula del
    contenido, así que vale para las filas sin huella. Con dos iguales ninguna se reintenta: se concilian a mano."""
    propia = con.run("SELECT fecha, contenido FROM garmin.plan_sesiones WHERE user_id = :u AND clave = CAST(:k AS UUID)",
                     u=usuario, k=str(clave))
    if not propia or propia[0][1] is None:
        return False
    fecha, marca = propia[0][0], huella(_json(propia[0][1]))
    return any(huella(_json(otro)) == marca for (otro,) in con.run(
        "SELECT contenido FROM garmin.plan_sesiones WHERE user_id = :u AND fecha = CAST(:f AS DATE) "
        "AND clave <> CAST(:k AS UUID) AND estado <> 'fallido' AND contenido IS NOT NULL",
        u=usuario, f=str(fecha), k=str(clave)))


def buscar_publicacion(clave):
    """La entrada duradera manda; si no la hay, la publicación temporal anterior."""
    def accion(con, usuario):
        filas = con.run(f"SELECT {_DURADERA} FROM garmin.plan_sesiones WHERE user_id = :u AND clave = CAST(:k AS UUID)",
                        u=usuario, k=str(clave))
        if filas:
            return {**_duradera(filas[0]), "repetida": _repetida(con, usuario, clave)}
        filas = con.run(f"SELECT {_PUBLICACION} FROM garmin.publicaciones_pdf WHERE user_id = :u "
                        "AND idempotency_key = CAST(:k AS UUID)", u=usuario, k=str(clave))
        return _temporal(filas[0]) if filas else None
    return _con_usuario(accion)


def listar_pendientes():
    """Lo que sigue sin resolver o sin programar, lo más reciente primero. Solo lee."""
    def accion(con, usuario):
        filas = con.run(
            f"SELECT {_DURADERA} FROM garmin.plan_sesiones WHERE user_id = :u "
            "AND estado IN ('en_progreso', 'creado_sin_programar', 'resultado_desconocido') "
            "ORDER BY creado_en DESC, id", u=usuario)
        return [{**_duradera(f), "repetida": _repetida(con, usuario, f[0])} for f in filas]
    return _con_usuario(accion)


def _misma_sesion(con, usuario, fecha, marca):
    """La entrada no fallida de ese día con el mismo contenido (aunque no tenga la huella guardada), o None."""
    for f in con.run(f"SELECT {_DURADERA} FROM garmin.plan_sesiones WHERE user_id = :u AND fecha = CAST(:f AS DATE) "
                     "AND estado <> 'fallido' AND contenido IS NOT NULL "
                     "ORDER BY (fase = 'reservada'), creado_en, id", u=usuario, f=str(fecha)):
        previa = _duradera(f)
        if huella(previa["contenido"]) == marca:
            return {**previa, "repetida": _repetida(con, usuario, f[0])}
    return None


def _liberar_no_enviadas(con, usuario, sesion_id, fecha, marca):
    """Cierra como fallidas las reservas caducadas que siguen en «reservada» (no llegaron a enviarse) y que
    bloquearían esta confirmación: mismo origen o mismo contenido y día."""
    for clave, origen, dia, contenido in con.run(
            "SELECT clave, origen_id, fecha, contenido FROM garmin.plan_sesiones WHERE user_id = :u "
            "AND estado = 'en_progreso' AND fase = 'reservada' "
            "AND actualizado < now() - make_interval(mins => :m) FOR UPDATE", u=usuario, m=MINUTOS_EN_CURSO):
        contenido = _json(contenido)
        igual = contenido is not None and dia.isoformat() == str(fecha) and huella(contenido) == marca
        if str(origen) != str(sesion_id) and not igual:
            continue
        con.run("UPDATE garmin.plan_sesiones SET estado = 'fallido', fase = 'resuelta', actualizado = now() "
                "WHERE user_id = :u AND clave = CAST(:k AS UUID)", u=usuario, k=str(clave))
        con.run("UPDATE garmin.publicaciones_pdf SET estado = 'fallido', actualizado_en = now() "
                "WHERE user_id = :u AND idempotency_key = CAST(:k AS UUID)", u=usuario, k=str(clave))


def reservar_publicacion(clave, sesion_id, fecha, contenido):
    """Apunta «en_progreso» y la versión definitiva, en una transacción, antes de llamar a Garmin.

    True: reservada. La entrada existente: la misma sesión ya está publicada o en camino. False: la clave o la sesión
    importada ya tienen publicación. En los dos últimos casos no se escribe nada."""
    marca = huella(contenido)

    def accion(con, usuario):
        def reservar():
            _liberar_no_enviadas(con, usuario, sesion_id, fecha, marca)
            if _misma_sesion(con, usuario, fecha, marca):
                return False
            if not con.run(
                    "INSERT INTO garmin.publicaciones_pdf (idempotency_key, user_id, sesion_id, estado, fecha_programada) "
                    "VALUES (CAST(:k AS UUID), :u, CAST(:s AS UUID), 'en_progreso', CAST(:f AS DATE)) "
                    "ON CONFLICT DO NOTHING RETURNING estado", k=str(clave), u=usuario, s=str(sesion_id), f=str(fecha)):
                return False
            return bool(con.run(
                "INSERT INTO garmin.plan_sesiones (id, user_id, clave, origen_id, fecha, contenido, estado, fase, huella) "
                "VALUES (CAST(:i AS UUID), :u, CAST(:k AS UUID), CAST(:s AS UUID), CAST(:f AS DATE), CAST(:c AS JSONB), "
                "'en_progreso', 'reservada', :h) ON CONFLICT DO NOTHING RETURNING estado", i=str(uuid.uuid4()),
                u=usuario, k=str(clave), s=str(sesion_id), f=str(fecha), c=json.dumps(contenido, ensure_ascii=False),
                h=marca))
        if _en_transaccion(con, reservar):
            return True
        # Después de deshacer: si otra petición ha ganado la carrera, aquí ya se ve
        return _misma_sesion(con, usuario, fecha, marca) or False
    return _con_usuario(accion)


def _copiar_a_temporal(con, usuario, clave, estado, identificador):
    """La publicación temporal sigue a la duradera, que es la que decide."""
    con.run("UPDATE garmin.publicaciones_pdf SET estado = coalesce(CAST(:e AS TEXT), estado), "
            "garmin_workout_id = coalesce(CAST(:w AS TEXT), garmin_workout_id), actualizado_en = now() "
            "WHERE user_id = :u AND idempotency_key = CAST(:k AS UUID)",
            e=estado, w=identificador, u=usuario, k=str(clave))


def _transicion(clave, intento, estado=None, fase=None, garmin_workout_id=None, desde_fase=None, caducada=False):
    """Cambia una operación en curso solo si sigue siendo del mismo intento (y, si se pide, en esa fase y caducada).
    False si ya no lo es: quien llama no envía ni insiste."""
    identificador = None if garmin_workout_id is None else str(garmin_workout_id)

    def accion(con, usuario):
        def cambiar():
            if not con.run(
                    "UPDATE garmin.plan_sesiones SET estado = coalesce(CAST(:e AS TEXT), estado), "
                    "fase = coalesce(CAST(:fa AS TEXT), fase), garmin_id = coalesce(CAST(:w AS TEXT), garmin_id), "
                    "actualizado = now() WHERE user_id = :u AND clave = CAST(:k AS UUID) AND estado = 'en_progreso' "
                    "AND intento = :n AND (CAST(:df AS TEXT) IS NULL OR fase = CAST(:df AS TEXT)) "
                    "AND (NOT CAST(:c AS BOOLEAN) OR actualizado < now() - make_interval(mins => :m)) RETURNING estado",
                    e=estado, fa=fase, w=identificador, u=usuario, k=str(clave), n=intento, df=desde_fase,
                    c=caducada, m=MINUTOS_EN_CURSO):
                return False
            _copiar_a_temporal(con, usuario, clave, estado, identificador)
            return True
        return _en_transaccion(con, cambiar)
    return _con_usuario(accion)


def marcar_fase(clave, intento, fase, desde):
    """Apunta la fase antes de cada llamada a Garmin."""
    return _transicion(clave, intento, fase=fase, desde_fase=desde)


def guardar_identificador(clave, intento, garmin_workout_id):
    """Nada más subir: si el programa se corta antes de programar, el identificador no se pierde."""
    return _transicion(clave, intento, fase="creada", garmin_workout_id=garmin_workout_id, desde_fase="creando")


def cerrar_abandonada(clave, intento, desde, estado, fase):
    """Cierra una operación a medias solo si sigue como se leyó: mismo intento, misma fase y caducada."""
    return _transicion(clave, intento, estado=estado, fase=fase, desde_fase=desde, caducada=True)


def marcar_publicacion(clave, intento, estado, garmin_workout_id=None, fase="resuelta"):
    """El resultado de un intento. Uno ya cerrado o sustituido no se cambia."""
    return _transicion(clave, intento, estado=estado, fase=fase, garmin_workout_id=garmin_workout_id)


def reservar_programacion(clave, intento):
    """Abre un reintento de programación y devuelve su número; None si otra petición se ha adelantado, si no consta
    que la programación faltara o si hay otra publicación igual (mismo día y contenido)."""
    def accion(con, usuario):
        def reservar():
            if _repetida(con, usuario, clave):
                return None
            filas = con.run(
                "UPDATE garmin.plan_sesiones SET estado = 'en_progreso', intento = intento + 1, actualizado = now() "
                "WHERE user_id = :u AND clave = CAST(:k AS UUID) AND estado = 'creado_sin_programar' "
                "AND fase = 'creada' AND garmin_id IS NOT NULL AND intento = :n RETURNING intento",
                u=usuario, k=str(clave), n=intento)
            if not filas:
                return None
            _copiar_a_temporal(con, usuario, clave, "en_progreso", None)
            return filas[0][0]
        return _en_transaccion(con, reservar)
    return _con_usuario(accion)
