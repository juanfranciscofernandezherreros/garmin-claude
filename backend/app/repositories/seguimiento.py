"""Seguimiento diario (spec 0102): un registro por día y usuario. El contenido nunca se escribe en el registro."""
import json

from app.repositories import connection


def _ejecutar(sql, **parametros):
    con = connection.conectar()
    try:
        usuario = connection.usuario_actual(con)
        return [{"fecha": f[0].isoformat(), "datos": f[1]} for f in con.run(sql, u=usuario, **parametros)]
    finally:
        con.close()


def listar():
    return _ejecutar("SELECT fecha, datos FROM garmin.seguimiento WHERE user_id = :u ORDER BY fecha")


def guardar(fecha, datos):
    return _ejecutar("INSERT INTO garmin.seguimiento (user_id, fecha, datos) VALUES (:u, CAST(:f AS DATE), CAST(:d AS JSONB)) "
                     "ON CONFLICT (user_id, fecha) DO UPDATE SET datos = EXCLUDED.datos, actualizado = now() "
                     "RETURNING fecha, datos", f=fecha, d=json.dumps(datos, ensure_ascii=False))[0]


def borrar(fecha):
    return _ejecutar("DELETE FROM garmin.seguimiento WHERE user_id = :u AND fecha = CAST(:f AS DATE) RETURNING fecha, datos",
                     f=fecha)
