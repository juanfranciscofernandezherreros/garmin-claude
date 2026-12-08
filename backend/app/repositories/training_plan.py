"""Lectura del plan (spec 0089, T014). Delega en plan_bd.leer(): mismo SQL, mismo usuario y mismo montaje."""
from app.domain.errors import ErrorLectura
from app.repositories import connection  # noqa: F401  (asegura la ruta del proyecto para los módulos actuales)


def leer():
    import plan_bd
    try:
        return plan_bd.leer()
    except plan_bd.PlanError as e:
        raise ErrorLectura(str(e)) from None


def resolver(plan):
    """Rellena los huecos del objetivo (plan_bd.resolver)."""
    import plan_bd
    return plan_bd.resolver(plan)


def es_valido(plan):
    """El formato del plan (spec 0010). El detalle de los errores sale por la salida estándar."""
    import comprobar
    return not comprobar.plan(datos=plan)
