"""Lectura del plan (spec 0089, T014). Delega en plan_bd.leer(): mismo SQL, mismo usuario y mismo montaje."""
from app.repositories import connection  # noqa: F401  (asegura la ruta del proyecto para los módulos actuales)


def leer():
    import plan_bd
    return plan_bd.leer()
