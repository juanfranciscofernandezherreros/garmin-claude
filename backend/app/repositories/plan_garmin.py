"""Copia local del calendario de Garmin y sesiones del plan que se comparan con ella (spec 0100).

Toda consulta filtra por el usuario actual. Nada se borra: lo que desaparece de Garmin queda marcado y una sesión del
plan se cancela con `cancelada_en`. No se guardan respuestas de Garmin, solo los campos de cada sesión.
"""
import json
import uuid
from datetime import datetime, timezone

from app.domain.calculations.publicacion import huella, situacion
from app.domain.errors import PlanError
from app.repositories import connection
from app.repositories.entrenamientos_pdf import MINUTOS_EN_CURSO

_COPIA = ("id, identidad, garmin_id, programacion_id, fecha, titulo, deporte, pasos, estado_detalle, presente, "
          "consultada_en")
_LOCAL = "id, fecha, contenido, estado, fase, garmin_id, actualizado, cancelada_en"
_DESCARGA = "desde, hasta, consultada_en, sesiones, incompletas, correcta, ultimo_intento"


def con_usuario(accion, que="leer el plan de Garmin"):
    """accion(con, usuario) con los errores de la base convertidos en PlanError, sin su texto."""
    con = connection.conectar()
    try:
        return accion(con, connection.usuario_actual(con))
    except PlanError:
        raise
    except Exception as e:
        raise PlanError(f"no se puede {que} ({type(e).__name__}); ¿falta la migración 0100?") from None
    finally:
        con.close()


def en_transaccion(con, accion):
    con.run("START TRANSACTION")
    try:
        resultado = accion()
        con.run("COMMIT")
        return resultado
    except BaseException:
        con.run("ROLLBACK")
        raise


def momento(valor):
    if valor is None:
        return None
    return valor.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _json(valor):
    return json.loads(valor) if isinstance(valor, str) else valor


def _texto_json(valor):
    return None if valor is None else json.dumps(valor, ensure_ascii=False)


def _copia(f):
    return {"id": str(f[0]), "identidad": f[1], "garmin_id": f[2], "programacion_id": f[3], "fecha": f[4].isoformat(),
            "titulo": f[5], "deporte": f[6], "pasos": _json(f[7]), "estado_detalle": f[8], "presente": f[9],
            "consultada_en": momento(f[10])}


def _local(f):
    contenido = _json(f[2])
    abandonada = (datetime.now(timezone.utc) - f[6]).total_seconds() > MINUTOS_EN_CURSO * 60
    estado, _ = situacion({"estado": f[3], "fase": f[4], "abandonada": abandonada, "con_id": bool(f[5])})
    return {"id": str(f[0]), "fecha": f[1].isoformat(), "titulo": contenido["nombre"] if contenido else
            "Sesión publicada", "deporte": "carrera", "pasos": contenido["pasos"] if contenido else None,
            "garmin_id": f[5], "estado": estado, "cancelada": f[7] is not None}


def _descarga(f):
    return {"desde": f[0].isoformat(), "hasta": f[1].isoformat(), "consultadaEn": momento(f[2]), "sesiones": f[3],
            "incompletas": f[4], "actualizada": f[5], "ultimoIntento": momento(f[6])}


# ------------------------------------------------------------------ copia de Garmin
def _poner(con, usuario, s):
    con.run(
        "INSERT INTO garmin.plan_garmin_copia (id, user_id, identidad, garmin_id, programacion_id, fecha, titulo, "
        "deporte, pasos, estado_detalle) VALUES (CAST(:i AS UUID), :u, :n, CAST(:g AS TEXT), CAST(:p AS TEXT), "
        "CAST(:f AS DATE), :t, :d, CAST(:pa AS JSONB), :e) ON CONFLICT (user_id, identidad) DO UPDATE SET "
        "garmin_id = EXCLUDED.garmin_id, programacion_id = coalesce(EXCLUDED.programacion_id, "
        "plan_garmin_copia.programacion_id), fecha = EXCLUDED.fecha, titulo = EXCLUDED.titulo, "
        "deporte = EXCLUDED.deporte, pasos = EXCLUDED.pasos, estado_detalle = EXCLUDED.estado_detalle, "
        "presente = true, consultada_en = now(), actualizado = now()",
        i=str(uuid.uuid4()), u=usuario, n=s["identidad"], g=s["garmin_id"], p=s["programacion_id"], f=s["fecha"],
        t=s["titulo"], d=s["deporte"], pa=_texto_json(s["pasos"]), e=s["estado_detalle"])


def guardar_descarga(desde, hasta, sesiones):
    """Toda la descarga en una transacción: si falla, la copia anterior queda como estaba."""
    def accion(con, usuario):
        def guardar():
            for s in sesiones:
                _poner(con, usuario, s)
            con.run("UPDATE garmin.plan_garmin_copia SET presente = false, actualizado = now() WHERE user_id = :u "
                    "AND presente AND fecha BETWEEN CAST(:d AS DATE) AND CAST(:h AS DATE) "
                    "AND identidad <> ALL(CAST(:ids AS TEXT[]))",
                    u=usuario, d=desde, h=hasta, ids=[s["identidad"] for s in sesiones])
            incompletas = sum(s["estado_detalle"] == "incompleto" for s in sesiones)
            return _descarga(con.run(
                "INSERT INTO garmin.plan_garmin_descargas (user_id, desde, hasta, consultada_en, sesiones, "
                "incompletas, correcta) VALUES (:u, CAST(:d AS DATE), CAST(:h AS DATE), now(), :s, :i, true) "
                "ON CONFLICT (user_id, desde, hasta) DO UPDATE SET consultada_en = now(), sesiones = :s, "
                "incompletas = :i, correcta = true, ultimo_intento = now(), actualizado = now() "
                f"RETURNING {_DESCARGA}", u=usuario, d=desde, h=hasta, s=len(sesiones), i=incompletas)[0])
        return en_transaccion(con, guardar)
    return con_usuario(accion, "guardar la descarga")


def anotar_fallo(desde, hasta):
    """El intento falló: se conserva lo descargado antes y se dice que no está al día."""
    def accion(con, usuario):
        con.run("INSERT INTO garmin.plan_garmin_descargas (user_id, desde, hasta, correcta) "
                "VALUES (:u, CAST(:d AS DATE), CAST(:h AS DATE), false) ON CONFLICT (user_id, desde, hasta) "
                "DO UPDATE SET correcta = false, ultimo_intento = now(), actualizado = now()",
                u=usuario, d=desde, h=hasta)
    con_usuario(accion, "guardar el resultado de la descarga")


def ultima_descarga():
    def accion(con, usuario):
        filas = con.run(f"SELECT {_DESCARGA} FROM garmin.plan_garmin_descargas WHERE user_id = :u "
                        "ORDER BY ultimo_intento DESC LIMIT 1", u=usuario)
        return _descarga(filas[0]) if filas else None
    return con_usuario(accion)


def cubre(desde, hasta):
    """La descarga válida que contiene ese intervalo, o None."""
    def accion(con, usuario):
        filas = con.run(
            f"SELECT {_DESCARGA} FROM garmin.plan_garmin_descargas WHERE user_id = :u AND consultada_en IS NOT NULL "
            "AND desde <= CAST(:d AS DATE) AND hasta >= CAST(:h AS DATE) ORDER BY consultada_en DESC LIMIT 1",
            u=usuario, d=desde, h=hasta)
        return _descarga(filas[0]) if filas else None
    return con_usuario(accion)


def copia(desde=None, hasta=None):
    def accion(con, usuario):
        return [_copia(f) for f in con.run(
            f"SELECT {_COPIA} FROM garmin.plan_garmin_copia WHERE user_id = :u "
            "AND (CAST(:d AS DATE) IS NULL OR fecha >= CAST(:d AS DATE)) "
            "AND (CAST(:h AS DATE) IS NULL OR fecha <= CAST(:h AS DATE)) ORDER BY fecha, identidad",
            u=usuario, d=desde, h=hasta)]
    return con_usuario(accion)


def copia_por_id(identificador):
    def accion(con, usuario):
        filas = con.run(f"SELECT {_COPIA} FROM garmin.plan_garmin_copia WHERE user_id = :u AND id = CAST(:i AS UUID)",
                        u=usuario, i=identificador)
        return _copia(filas[0]) if filas else None
    return con_usuario(accion)


def poner_copia(sesion):
    """Tras escribir en Garmin: la copia queda como lo escrito."""
    con_usuario(lambda con, usuario: _poner(con, usuario, sesion), "actualizar la copia de Garmin")


def cambiar_copia(identificador, identidad, fecha, titulo, pasos):
    def accion(con, usuario):
        con.run("UPDATE garmin.plan_garmin_copia SET identidad = :n, fecha = CAST(:f AS DATE), titulo = :t, "
                "pasos = CAST(:pa AS JSONB), estado_detalle = :e, actualizado = now() "
                "WHERE user_id = :u AND id = CAST(:i AS UUID)",
                n=identidad, f=fecha, t=titulo, pa=_texto_json(pasos), e="completo" if pasos is not None else
                "incompleto", u=usuario, i=identificador)
    con_usuario(accion, "actualizar la copia de Garmin")


def para_vista():
    """Lo que PLAN enseña de Garmin: la última descarga y las sesiones que siguen en la copia."""
    descarga = ultima_descarga()
    if not descarga:
        return {"descarga": None, "sesiones": []}
    return {"descarga": descarga, "sesiones": [s for s in copia(descarga["desde"], descarga["hasta"]) if s["presente"]]}


# ------------------------------------------------------------------ sesiones del plan
def locales(desde, hasta):
    def accion(con, usuario):
        return [_local(f) for f in con.run(
            f"SELECT {_LOCAL} FROM garmin.plan_sesiones WHERE user_id = :u AND estado <> 'fallido' "
            "AND fecha BETWEEN CAST(:d AS DATE) AND CAST(:h AS DATE) ORDER BY fecha, creado_en, id",
            u=usuario, d=desde, h=hasta)]
    return con_usuario(accion)


def local(identificador):
    def accion(con, usuario):
        filas = con.run(f"SELECT {_LOCAL} FROM garmin.plan_sesiones WHERE user_id = :u AND id = CAST(:i AS UUID) "
                        "AND estado <> 'fallido'", u=usuario, i=identificador)
        return _local(filas[0]) if filas else None
    return con_usuario(accion)


def _marca(contenido):
    return huella(contenido)


def crear_local(fecha, contenido, garmin_id):
    """La sesión de Garmin pasa a ser una sesión del plan, aparte de la previsión base. False si ya la hay."""
    def accion(con, usuario):
        if con.run("SELECT 1 FROM garmin.plan_sesiones WHERE user_id = :u AND garmin_id = :g "
                   "AND fecha = CAST(:f AS DATE) AND estado <> 'fallido'", u=usuario, g=garmin_id, f=fecha):
            return False
        return bool(con.run(
            "INSERT INTO garmin.plan_sesiones (id, user_id, clave, origen_id, fecha, contenido, estado, fase, "
            "garmin_id, huella) VALUES (CAST(:i AS UUID), :u, CAST(:k AS UUID), CAST(:o AS UUID), CAST(:f AS DATE), "
            "CAST(:c AS JSONB), 'programado', 'resuelta', :g, :h) ON CONFLICT DO NOTHING RETURNING id",
            i=str(uuid.uuid4()), u=usuario, k=str(uuid.uuid4()), o=str(uuid.uuid4()), f=fecha,
            c=_texto_json(contenido), g=garmin_id, h=_marca(contenido)))
    return con_usuario(accion, "guardar la sesión del plan")


def actualizar_local(identificador, fecha, contenido, garmin_id):
    """False si la sesión ya no está o si ese día hay otra igual."""
    def accion(con, usuario):
        if con.run("SELECT 1 FROM garmin.plan_sesiones WHERE user_id = :u AND fecha = CAST(:f AS DATE) "
                   "AND huella = :h AND estado <> 'fallido' AND id <> CAST(:i AS UUID)",
                   u=usuario, f=fecha, h=_marca(contenido), i=identificador):
            return False
        return bool(con.run(
            "UPDATE garmin.plan_sesiones SET fecha = CAST(:f AS DATE), contenido = CAST(:c AS JSONB), huella = :h, "
            "garmin_id = :g, cancelada_en = NULL, actualizado = now() WHERE user_id = :u AND id = CAST(:i AS UUID) "
            "AND estado = 'programado' RETURNING id",
            f=fecha, c=_texto_json(contenido), h=_marca(contenido), g=garmin_id, u=usuario, i=identificador))
    return con_usuario(accion, "guardar la sesión del plan")


def enlazar_local(identificador, garmin_id):
    def accion(con, usuario):
        return bool(con.run(
            "UPDATE garmin.plan_sesiones SET garmin_id = :g, actualizado = now() WHERE user_id = :u "
            "AND id = CAST(:i AS UUID) AND estado = 'programado' RETURNING id",
            g=garmin_id, u=usuario, i=identificador))
    return con_usuario(accion, "enlazar la sesión del plan")


def borrar_local(identificador):
    """Borrado físico de la sesión y de su copia descargada si ya no está en Garmin (spec 0100, FR-008)."""
    def accion(con, usuario):
        filas = con.run(
            "DELETE FROM garmin.plan_sesiones WHERE user_id = :u AND id = CAST(:i AS UUID) AND estado = 'programado' "
            "RETURNING garmin_id", u=usuario, i=identificador)
        if not filas:
            return False
        if filas[0][0]:
            con.run("DELETE FROM garmin.plan_garmin_copia WHERE user_id = :u AND garmin_id = :g AND NOT presente",
                    u=usuario, g=filas[0][0])
        return True
    return con_usuario(accion, "borrar la sesión del plan")
