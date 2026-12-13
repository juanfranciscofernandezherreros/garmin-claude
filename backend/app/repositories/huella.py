"""Algo que cambia cuando cambia cualquier dato del dashboard (spec 0090): filas y última modificación de cada tabla."""
from app.repositories import connection

TABLAS = ("plan", "actividades", "diario", "pesos", "bascula", "metricas", "plan_sesiones")


def leer():
    partes = ", ".join(f"(SELECT count(*)::text || '/' || coalesce(max(actualizado)::text, '') FROM garmin.{t} WHERE user_id = :u)"
                       for t in TABLAS)
    partes += ", (SELECT max(fecha)::text FROM garmin.cargas WHERE user_id = :u)"
    con = connection.conectar()
    try:
        usuario = connection.usuario_actual(con)
        return (usuario, *con.run(f"SELECT {partes}", u=usuario)[0])
    except connection.PlanError:
        raise
    except Exception as e:
        raise connection.PlanError(f"no se pueden leer los datos de la base ({type(e).__name__})") from None
    finally:
        con.close()
