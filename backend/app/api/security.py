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


# ------------------------------------------------------------------ lista positiva de operaciones (spec 0106, T018)
# La misma que app/_lib/autorizacion.mjs (una prueba lo comprueba) y que contracts/matriz-operaciones.md. Cada entrada:
# (método, ruta canónica, quién puede en la nube). «usuario» es cualquier cuenta activa verificada; «propietario», la
# cuenta con ROLE_OWNER; «mcp», el conector personal del propietario (solo lectura). Lo que no está, se deniega.
import re as _re

_SEG = r"[A-Za-z0-9_-]{1,64}"
_FECHA = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"
_CLAVE_PLAN = r"(?:[A-Za-z0-9_.~!$&'()*+,;=:@-]|%[0-9A-Fa-f]{2}){1,200}(?:/(?:[A-Za-z0-9_.~!$&'()*+,;=:@-]|%[0-9A-Fa-f]{2}){1,200}){0,4}"
TODOS, PROPIETARIO, LECTURA = frozenset({"usuario", "propietario"}), frozenset({"propietario"}), frozenset(
    {"usuario", "propietario", "mcp"})
OPERACIONES = (
    ("GET", "/api/v1/health", TODOS),
    ("GET", "/api/v1/bascula", LECTURA),
    ("PUT", f"/api/v1/bascula/{_FECHA}", TODOS),
    ("DELETE", f"/api/v1/bascula/{_FECHA}", TODOS),
    ("GET", "/api/v1/comidas", LECTURA),
    ("POST", "/api/v1/comidas", TODOS),
    ("PATCH", "/api/v1/comidas/[0-9]{1,18}", TODOS),
    ("DELETE", "/api/v1/comidas/[0-9]{1,18}", TODOS),
    ("GET", "/api/v1/comparacion", LECTURA),
    ("GET", "/api/v1/dashboard", TODOS),
    ("POST", "/api/v1/entrenamientos-pdf/interpretar", PROPIETARIO),
    ("GET", "/api/v1/entrenamientos-pdf/publicaciones", PROPIETARIO),
    ("POST", "/api/v1/entrenamientos-pdf/publicaciones", PROPIETARIO),
    ("POST", f"/api/v1/entrenamientos-pdf/publicaciones/{_SEG}/programar", PROPIETARIO),
    ("GET", "/api/v1/estado", LECTURA),
    ("GET", "/api/v1/notas", LECTURA),
    ("POST", "/api/v1/notas", TODOS),
    ("PATCH", "/api/v1/notas/[0-9]{1,18}", TODOS),
    ("DELETE", "/api/v1/notas/[0-9]{1,18}", TODOS),
    ("GET", "/api/v1/peso", LECTURA),
    ("PUT", f"/api/v1/peso/{_FECHA}", TODOS),
    ("DELETE", f"/api/v1/peso/{_FECHA}", TODOS),
    ("GET", "/api/v1/plan", LECTURA),
    ("PATCH", "/api/v1/plan", TODOS),
    ("GET", "/api/v1/plan/borrador", TODOS),
    ("PUT", f"/api/v1/plan/borrador/{_SEG}/{_CLAVE_PLAN}", TODOS),
    ("DELETE", f"/api/v1/plan/borrador/{_SEG}/{_CLAVE_PLAN}", TODOS),
    ("DELETE", "/api/v1/plan/borrador", TODOS),
    ("POST", "/api/v1/plan/borrador/publicar", TODOS),
    ("PUT", f"/api/v1/plan/{_SEG}/{_CLAVE_PLAN}", TODOS),
    ("DELETE", f"/api/v1/plan/{_SEG}/{_CLAVE_PLAN}", TODOS),
    ("GET", "/api/v1/recalculo", LECTURA),
    # T038: hoy el propietario lo puede usar en la nube; si escribe en Garmin, lo decide el propietario (pendiente)
    ("POST", "/api/v1/recalculo", PROPIETARIO),
    ("GET", "/api/v1/seguimiento", LECTURA),
    ("PUT", f"/api/v1/seguimiento/{_FECHA}", TODOS),
    ("DELETE", f"/api/v1/seguimiento/{_FECHA}", TODOS),
    ("POST", "/api/v1/sync", PROPIETARIO),
    ("POST", "/api/v1/garmin-personal/comprobacion", PROPIETARIO),  # spec 0107
    ("GET", "/api/v1/vistas", LECTURA),
    ("GET", "/api/v1/cuenta", TODOS),
    ("PATCH", "/api/v1/cuenta", TODOS),
    ("PUT", "/api/v1/cuenta/privacidad", TODOS),
    ("POST", "/api/v1/cuenta/exportacion", TODOS),
    ("GET", "/api/v1/cuenta/exportacion", TODOS),
    ("POST", "/api/v1/cuenta/eliminacion", TODOS),
    ("GET", "/api/v1/vistas/actividad/[0-9]{1,20}", LECTURA),
    # POST /api/v1/plan-garmin/sincronizacion: solo desde el PC (settings.RUTAS_SOLO_PC); en la nube, nadie
)
_COMPILADAS = tuple((m, _re.compile(p), quien) for m, p, quien in OPERACIONES)
_PROHIBIDO = _re.compile(r"//|/\.{1,2}(?:/|$)|\\|%(?:2[eEfF]|5[cC]|00)|[\x00-\x20\x7f]")


def ruta_canonica(ruta):
    """True si la ruta no lleva separadores codificados, «..», barras dobles ni caracteres de control."""
    return isinstance(ruta, str) and ruta.startswith("/api/v1/") and not _PROHIBIDO.search(ruta)


def autorizar(metodo, ruta, rol, origen="web"):
    """True si la operación está en la lista positiva para ese rol («usuario» o «propietario») y origen (web o mcp)."""
    if rol not in ("usuario", "propietario") or origen not in ("web", "mcp") or not ruta_canonica(ruta):
        return False
    if origen == "mcp" and (rol != "propietario" or metodo != "GET"):
        return False
    quien_pide = "mcp" if origen == "mcp" else rol
    return any(m == metodo and patron.fullmatch(ruta) and quien_pide in quien for m, patron, quien in _COMPILADAS)
