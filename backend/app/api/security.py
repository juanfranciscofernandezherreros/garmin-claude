"""Defensas de la API local (spec 0089, T006): loopback, host, origen y cabecera. Sin login ni cookies."""
from app.api.errors import ApiErrorException
from app.config import settings as s


def _nombre_de_host(host):
    return host.rsplit(":", 1)[0] if host and ":" in host else host


def validar_peticion(host, origen, cabecera_local, exigir_cabecera=True):
    """Lanza ApiErrorException 403 si la petición no es local o no viene de un origen permitido.
    En modo lambda (spec 0103, D2), el host es el fijo de la entrada de Lambda y el origen, el de Amplify."""
    hosts, origenes = s.permitidos()
    if _nombre_de_host(host) not in hosts:
        raise ApiErrorException(403, "no_permitido", "Petición no permitida.")
    if origen is not None and origen not in origenes:
        raise ApiErrorException(403, "no_permitido", "Petición no permitida.")
    if exigir_cabecera and cabecera_local != s.VALOR_CABECERA_LOCAL:
        raise ApiErrorException(403, "no_permitido", "Petición no permitida.")
