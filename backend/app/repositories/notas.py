"""Notas del usuario (spec 0089, T017). Mismo SQL que operar() de notas_local.py, siempre filtrado por usuario."""
from app.domain.errors import ErrorLectura
from app.repositories import connection

CAMPOS = "id, fecha, texto"


def _fila(f):
    return {"id": f[0], "fecha": f[1].isoformat(), "texto": f[2]}


def _ejecutar(sql, **parametros):
    import plan_bd
    try:
        con = connection.abrir()
        try:
            usuario = plan_bd.usuario_actual(con)
            return [_fila(f) for f in con.run(sql, u=usuario, **parametros)]
        finally:
            con.close()
    except plan_bd.PlanError as e:
        raise ErrorLectura(str(e)) from None


def listar():
    return _ejecutar(f"SELECT {CAMPOS} FROM garmin.notas WHERE user_id = :u ORDER BY fecha DESC, id")


def crear(fecha, texto):
    return _ejecutar("INSERT INTO garmin.notas (user_id, fecha, texto) VALUES (:u, CAST(:f AS DATE), :t) "
                     f"RETURNING {CAMPOS}", f=fecha, t=texto)


def cambiar(nota_id, texto):
    return _ejecutar("UPDATE garmin.notas SET texto = :t, modificada = now() WHERE user_id = :u AND id = :i "
                     f"RETURNING {CAMPOS}", t=texto, i=nota_id)


def borrar(nota_id):
    return _ejecutar(f"DELETE FROM garmin.notas WHERE user_id = :u AND id = :i RETURNING {CAMPOS}", i=nota_id)
