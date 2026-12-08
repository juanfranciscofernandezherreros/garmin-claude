"""Agenda de comidas (spec 0089, T017). Mismo SQL que operar_comidas() de notas_local.py, filtrado por usuario."""
from app.domain.errors import ErrorLectura
from app.repositories import connection

CAMPOS = "id, fecha, momento, texto"


def _fila(f):
    return {"id": f[0], "fecha": f[1].isoformat(), "momento": f[2], "texto": f[3]}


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
    return _ejecutar(f"SELECT {CAMPOS} FROM garmin.comidas WHERE user_id = :u ORDER BY fecha DESC, momento, id")


def crear(fecha, momento, texto):
    return _ejecutar("INSERT INTO garmin.comidas (user_id, fecha, momento, texto) "
                     f"VALUES (:u, CAST(:f AS DATE), :m, :t) RETURNING {CAMPOS}", f=fecha, m=momento, t=texto)


def cambiar(comida_id, momento, texto):
    return _ejecutar("UPDATE garmin.comidas SET momento = :m, texto = :t, modificada = now() "
                     f"WHERE user_id = :u AND id = :i RETURNING {CAMPOS}", m=momento, t=texto, i=comida_id)


def borrar(comida_id):
    return _ejecutar(f"DELETE FROM garmin.comidas WHERE user_id = :u AND id = :i RETURNING {CAMPOS}", i=comida_id)
