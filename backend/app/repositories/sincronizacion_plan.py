"""Diferencias y operaciones de la sincronización del plan (spec 0100). Toda consulta filtra por el usuario actual.

Las transiciones de una operación están condicionadas al estado y al intento: quien llega tarde no cambia nada.
"""
import uuid

from app.repositories.plan_garmin import con_usuario, en_transaccion, momento

MINUTOS_EN_CURSO = 5  # una operación a medias más vieja se quedó cortada (reinicio)
MAXIMO_HISTORIAL = 200

_DIFERENCIA = ("id, par, local_id, copia_id, tipo, motivo, decision, sugerida, fecha, huella_local, huella_garmin, "
               "base_local, base_garmin, desde, hasta, comparada_en")
_OPERACION = ("id, diferencia_id, par, accion, direccion, estado, intento, fecha, titulo, local_id, copia_id, "
              "garmin_id, huella_local, huella_garmin, resultado, creada_en, confirmada_en, actualizado")
ABIERTAS = ("confirmada", "en_curso", "incierta")


def _id(valor):
    return None if valor is None else str(valor)


def _diferencia(f):
    return {"id": str(f[0]), "par": f[1], "local_id": _id(f[2]), "copia_id": _id(f[3]), "tipo": f[4], "motivo": f[5],
            "decision": f[6], "sugerida": f[7], "fecha": f[8].isoformat(), "huella_local": f[9],
            "huella_garmin": f[10], "base_local": f[11], "base_garmin": f[12], "desde": f[13].isoformat(),
            "hasta": f[14].isoformat(), "comparada_en": momento(f[15])}


def _operacion(f):
    return {"id": str(f[0]), "diferencia_id": _id(f[1]), "par": f[2], "accion": f[3], "direccion": f[4],
            "estado": f[5], "intento": f[6], "fecha": f[7].isoformat(), "titulo": f[8], "local_id": _id(f[9]),
            "copia_id": _id(f[10]), "garmin_id": f[11], "huella_local": f[12], "huella_garmin": f[13],
            "resultado": f[14], "creada_en": momento(f[15]), "confirmada_en": momento(f[16]),
            "actualizado": momento(f[17])}


# ------------------------------------------------------------------ diferencias
def anteriores():
    """{par: fila} de todas las comparaciones: de aquí sale cómo estaba cada lado la última vez."""
    def accion(con, usuario):
        filas = con.run(f"SELECT {_DIFERENCIA} FROM garmin.plan_garmin_diferencias WHERE user_id = :u", u=usuario)
        return {f[1]: _diferencia(f) for f in filas}
    return con_usuario(accion)


def guardar_diferencias(desde, hasta, diferencias):
    """La comparación nueva sustituye a la anterior (no se borra nada: deja de estar vigente). Devuelve las filas."""
    def accion(con, usuario):
        def guardar():
            con.run("UPDATE garmin.plan_garmin_diferencias SET vigente = false, actualizado = now() "
                    "WHERE user_id = :u AND vigente", u=usuario)
            salida = []
            for d in diferencias:
                fila = con.run(
                    "INSERT INTO garmin.plan_garmin_diferencias (id, user_id, par, local_id, copia_id, tipo, motivo, "
                    "decision, sugerida, fecha, huella_local, huella_garmin, base_local, base_garmin, desde, hasta) "
                    "VALUES (CAST(:i AS UUID), :u, :par, CAST(:l AS UUID), CAST(:c AS UUID), :t, :m, "
                    "CAST(:de AS TEXT), CAST(:su AS TEXT), CAST(:f AS DATE), CAST(:hl AS TEXT), CAST(:hg AS TEXT), "
                    "CAST(:bl AS TEXT), CAST(:bg AS TEXT), CAST(:d AS DATE), CAST(:h AS DATE)) "
                    "ON CONFLICT (user_id, par) DO UPDATE SET local_id = EXCLUDED.local_id, "
                    "copia_id = EXCLUDED.copia_id, tipo = EXCLUDED.tipo, motivo = EXCLUDED.motivo, "
                    "decision = EXCLUDED.decision, sugerida = EXCLUDED.sugerida, fecha = EXCLUDED.fecha, "
                    "huella_local = EXCLUDED.huella_local, huella_garmin = EXCLUDED.huella_garmin, "
                    "base_local = EXCLUDED.base_local, base_garmin = EXCLUDED.base_garmin, vigente = true, "
                    "desde = EXCLUDED.desde, hasta = EXCLUDED.hasta, comparada_en = now(), actualizado = now() "
                    f"RETURNING {_DIFERENCIA}",
                    i=str(uuid.uuid4()), u=usuario, par=d["par"], l=d["local_id"], c=d["copia_id"], t=d["tipo"],
                    m=d["motivo"], de=d["decision"], su=d["sugerida"], f=d["fecha"], hl=d["huella_local"],
                    hg=d["huella_garmin"], bl=d["base_local"], bg=d["base_garmin"], d=desde, h=hasta)[0]
                salida.append(_diferencia(fila))
            return salida
        return en_transaccion(con, guardar)
    return con_usuario(accion, "guardar la comparación")


def diferencias():
    def accion(con, usuario):
        return [_diferencia(f) for f in con.run(
            f"SELECT {_DIFERENCIA} FROM garmin.plan_garmin_diferencias WHERE user_id = :u AND vigente "
            "ORDER BY fecha, par", u=usuario)]
    return con_usuario(accion)


def diferencia(identificador):
    def accion(con, usuario):
        filas = con.run(f"SELECT {_DIFERENCIA} FROM garmin.plan_garmin_diferencias WHERE user_id = :u "
                        "AND id = CAST(:i AS UUID) AND vigente", u=usuario, i=identificador)
        return _diferencia(filas[0]) if filas else None
    return con_usuario(accion)


def decidir(identificador, decision):
    def accion(con, usuario):
        con.run("UPDATE garmin.plan_garmin_diferencias SET decision = :de, actualizado = now() WHERE user_id = :u "
                "AND id = CAST(:i AS UUID)", de=decision, u=usuario, i=identificador)
    con_usuario(accion, "guardar la decisión")


# ------------------------------------------------------------------ operaciones
def hay_abierta(par, local_id=None, copia_id=None):
    """Alguna operación en marcha o sin resolver sobre esa pareja o sobre cualquiera de sus dos lados."""
    def accion(con, usuario):
        return bool(con.run(
            "SELECT 1 FROM garmin.plan_garmin_operaciones WHERE user_id = :u AND estado = ANY(CAST(:e AS TEXT[])) "
            "AND (par = :p OR local_id = CAST(:l AS UUID) OR copia_id = CAST(:c AS UUID)) LIMIT 1",
            u=usuario, e=list(ABIERTAS), p=par, l=local_id, c=copia_id))
    return con_usuario(accion)


def ya_aplicada(par, accion_, direccion, huella_local, huella_garmin):
    def accion(con, usuario):
        return bool(con.run(
            "SELECT 1 FROM garmin.plan_garmin_operaciones WHERE user_id = :u AND par = :p AND accion = :a "
            "AND direccion = :d AND estado IN ('aplicada', 'resuelta') "
            "AND huella_local IS NOT DISTINCT FROM CAST(:hl AS TEXT) "
            "AND huella_garmin IS NOT DISTINCT FROM CAST(:hg AS TEXT) LIMIT 1",
            u=usuario, p=par, a=accion_, d=direccion, hl=huella_local, hg=huella_garmin))
    return con_usuario(accion)


def descartar_pendientes(par):
    """Lo preparado y no confirmado de esa pareja se sustituye: nunca llegó a ejecutarse."""
    def accion(con, usuario):
        con.run("DELETE FROM garmin.plan_garmin_operaciones WHERE user_id = :u AND par = :p AND estado = 'pendiente' "
                "AND confirmada_en IS NULL", u=usuario, p=par)
    con_usuario(accion, "preparar la operación")


def crear_operacion(op):
    def accion(con, usuario):
        return _operacion(con.run(
            "INSERT INTO garmin.plan_garmin_operaciones (id, user_id, diferencia_id, par, accion, direccion, estado, "
            "fecha, titulo, local_id, copia_id, huella_local, huella_garmin) VALUES (CAST(:i AS UUID), :u, "
            "CAST(:df AS UUID), :p, :a, :d, 'pendiente', CAST(:f AS DATE), :t, CAST(:l AS UUID), CAST(:c AS UUID), "
            f"CAST(:hl AS TEXT), CAST(:hg AS TEXT)) RETURNING {_OPERACION}",
            i=str(uuid.uuid4()), u=usuario, df=op["diferencia_id"], p=op["par"], a=op["accion"], d=op["direccion"],
            f=op["fecha"], t=op["titulo"], l=op["local_id"], c=op["copia_id"], hl=op["huella_local"],
            hg=op["huella_garmin"])[0])
    return con_usuario(accion, "preparar la operación")


def operacion(identificador):
    def accion(con, usuario):
        filas = con.run(f"SELECT {_OPERACION} FROM garmin.plan_garmin_operaciones WHERE user_id = :u "
                        "AND id = CAST(:i AS UUID)", u=usuario, i=identificador)
        return _operacion(filas[0]) if filas else None
    return con_usuario(accion)


def operaciones():
    def accion(con, usuario):
        return [_operacion(f) for f in con.run(
            f"SELECT {_OPERACION} FROM garmin.plan_garmin_operaciones WHERE user_id = :u "
            "ORDER BY creada_en DESC, id LIMIT :n", u=usuario, n=MAXIMO_HISTORIAL)]
    return con_usuario(accion)


def transicion(identificador, desde, intento, estado, resultado=None, garmin_id=None, confirmar=False,
               sumar_intento=False):
    """True solo si la operación seguía en `desde` y en ese intento. Con otra igual abierta, False."""
    def accion(con, usuario):
        try:
            return bool(con.run(
                "UPDATE garmin.plan_garmin_operaciones SET estado = :e, resultado = CAST(:r AS TEXT), "
                "garmin_id = coalesce(CAST(:g AS TEXT), garmin_id), intento = intento + :s, "
                "confirmada_en = CASE WHEN CAST(:c AS BOOLEAN) THEN now() ELSE confirmada_en END, "
                "actualizado = now() WHERE user_id = :u AND id = CAST(:i AS UUID) AND estado = :de AND intento = :n "
                "RETURNING id", e=estado, r=resultado, g=garmin_id, s=1 if sumar_intento else 0, c=confirmar,
                u=usuario, i=identificador, de=desde, n=intento))
        except Exception as e:  # la restricción de operaciones abiertas: otra petición se ha adelantado
            if "plan_garmin_operaciones_abiertas" in str(e):
                return False
            raise
    return con_usuario(accion, "guardar el estado de la operación")


def cerrar_abandonadas():
    """Lo cortado a medias: en curso queda incierto; confirmada sin empezar no llegó a escribir nada."""
    def accion(con, usuario):
        con.run("UPDATE garmin.plan_garmin_operaciones SET estado = 'incierta', actualizado = now(), "
                "resultado = 'Se interrumpió: compruébalo antes de repetir.' WHERE user_id = :u "
                "AND estado = 'en_curso' AND actualizado < now() - make_interval(mins => :m)",
                u=usuario, m=MINUTOS_EN_CURSO)
        con.run("UPDATE garmin.plan_garmin_operaciones SET estado = 'rechazada', actualizado = now(), "
                "resultado = 'Se interrumpió antes de escribir nada.' WHERE user_id = :u AND estado = 'confirmada' "
                "AND actualizado < now() - make_interval(mins => :m)", u=usuario, m=MINUTOS_EN_CURSO)
    con_usuario(accion, "revisar las operaciones")


def recuentos():
    def accion(con, usuario):
        pendientes, inciertas = con.run(
            "SELECT count(*) FILTER (WHERE estado IN ('pendiente', 'confirmada', 'en_curso', 'rechazada')), "
            "count(*) FILTER (WHERE estado = 'incierta') FROM garmin.plan_garmin_operaciones WHERE user_id = :u",
            u=usuario)[0]
        conflictos = con.run(
            "SELECT count(*) FROM garmin.plan_garmin_diferencias WHERE user_id = :u AND vigente "
            "AND tipo IN ('conflicto', 'posible_duplicado') AND decision IS DISTINCT FROM 'conservar_ambas'",
            u=usuario)[0][0]
        return {"pendientes": pendientes, "conflictos": conflictos, "inciertas": inciertas}
    return con_usuario(accion)


def ultima_comparacion():
    def accion(con, usuario):
        filas = con.run("SELECT desde, hasta, comparada_en FROM garmin.plan_garmin_diferencias WHERE user_id = :u "
                        "AND vigente ORDER BY comparada_en DESC LIMIT 1", u=usuario)
        if not filas:
            return None
        desde, hasta, cuando = filas[0]
        return {"desde": desde.isoformat(), "hasta": hasta.isoformat(), "comparadaEn": momento(cuando)}
    return con_usuario(accion)
