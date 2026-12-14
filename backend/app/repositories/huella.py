"""Algo que cambia cuando cambia cualquier dato del dashboard (spec 0090): filas y última modificación de cada tabla.
También cuando una publicación a medias caduca (spec 0099): pasa a verse de otra forma sin que se escriba nada."""
from app.repositories import connection
from app.repositories.entrenamientos_pdf import MINUTOS_EN_CURSO

TABLAS = ("plan", "actividades", "diario", "pesos", "bascula", "metricas", "plan_sesiones", "plan_garmin_copia",
          "plan_garmin_descargas")


def leer():
    partes = ", ".join(f"(SELECT count(*)::text || '/' || coalesce(max(actualizado)::text, '') FROM garmin.{t} WHERE user_id = :u)"
                       for t in TABLAS)
    partes += ", (SELECT max(fecha)::text FROM garmin.cargas WHERE user_id = :u)"
    partes += (", (SELECT count(*)::text FROM garmin.plan_sesiones WHERE user_id = :u AND estado = 'en_progreso' "
               "AND actualizado < now() - make_interval(mins => :m))")
    con = connection.conectar()
    try:
        usuario = connection.usuario_actual(con)
        return (usuario, *con.run(f"SELECT {partes}", u=usuario, m=MINUTOS_EN_CURSO)[0])
    except connection.PlanError:
        raise
    except Exception as e:
        raise connection.PlanError(f"no se pueden leer los datos de la base ({type(e).__name__})") from None
    finally:
        con.close()
