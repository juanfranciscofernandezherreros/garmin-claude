"""Lecturas de Garmin (spec 0089, T014). Traslada sin cambios la consulta de datos_bd.leer_todo(): mismo SQL,
mismo usuario y misma foto de tablas. El repositorio solo la expone al servicio."""
from app.domain.errors import ErrorLectura
from app.repositories import connection  # noqa: F401  (asegura la ruta del proyecto para los módulos actuales)


def leer_todo():
    import datos_bd
    import plan_bd
    try:
        return datos_bd.leer_todo()
    except plan_bd.PlanError as e:  # sus mensajes no llevan la cadena de conexión
        raise ErrorLectura(str(e)) from None
