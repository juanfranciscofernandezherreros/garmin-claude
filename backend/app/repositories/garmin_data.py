"""Lecturas de Garmin (spec 0089, T014). Traslada sin cambios la consulta de datos_bd.leer_todo(): mismo SQL,
mismo usuario y misma foto de tablas. El repositorio solo la expone al servicio."""
from app.repositories import connection  # noqa: F401  (asegura la ruta del proyecto para los módulos actuales)


def leer_todo():
    import datos_bd
    return datos_bd.leer_todo()
