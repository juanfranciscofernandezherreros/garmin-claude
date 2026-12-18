"""Configuración del backend (spec 0089, T005). Solo lee el entorno; no guarda ni muestra secretos."""
import os
import re
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]  # la carpeta del proyecto: .env, .garmin_tokens y sync.log
HOST = "127.0.0.1"
PUERTO_API = 5182
PUERTO_FRONTEND = 5180
HOSTS_PERMITIDOS = frozenset({"127.0.0.1", "localhost"})
ORIGENES_PERMITIDOS = frozenset({
    f"http://127.0.0.1:{PUERTO_FRONTEND}",
    f"http://localhost:{PUERTO_FRONTEND}",
})
CABECERA_LOCAL = "X-Notas"
VALOR_CABECERA_LOCAL = "1"
# Límites: texto de notas y comidas, y tamaño del cuerpo de una petición.
MAXIMO_TEXTO = 2000
MAXIMO_CUERPO_BYTES = 20000
# Spec 0098: la única ruta que admite más, y solo para un PDF (10 MB, inclusive).
RUTA_PDF = "/api/v1/entrenamientos-pdf/interpretar"
MAXIMO_PDF_BYTES = 10_000_000
MAXIMO_PDF_NUBE_BYTES = 4_000_000  # en Lambda: el evento no puede pasar de 6 MB, y va en base64 (D6)
NIVELES_LOG = frozenset({"DEBUG", "INFO", "WARNING", "ERROR"})

# Spec 0103, D2: la misma API dentro de una Lambda privada que solo invoca Amplify. Sin GARMIN_API_MODO, local.
MODO_API = "GARMIN_API_MODO"
ORIGEN_API = "GARMIN_API_ORIGEN"
HOST_LAMBDA = "garmin-lambda.interno"  # el que pone la entrada de Lambda; nadie más llega a la función
_ORIGEN_HTTPS = re.compile(r"https://[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+")
# Lo que solo se hace desde el PC (D1, excepción E4): Garmin, Ollama y los subprocesos de sincronizar.
RUTAS_SOLO_PC = ("/api/v1/plan-garmin",)  # sincronizar sale de aquí con D5 (spec 0103)
PREFIJO_PDF = "/api/v1/entrenamientos-pdf"


def modo_api(entorno=None):
    valores = os.environ if entorno is None else entorno
    modo = (valores.get(MODO_API) or "local").strip().lower()
    if modo not in ("local", "lambda"):
        raise ValueError("GARMIN_API_MODO debe ser local o lambda")
    return modo


def origen_lambda(entorno=None):
    """El origen de la web de Amplify: https y un nombre de host, sin ruta ni puerto."""
    valores = os.environ if entorno is None else entorno
    origen = (valores.get(ORIGEN_API) or "").strip()
    if not _ORIGEN_HTTPS.fullmatch(origen):
        raise ValueError("GARMIN_API_ORIGEN debe ser https://<host>")
    return origen


def permitidos(entorno=None):
    """(hosts, orígenes) que acepta la API en el modo activo."""
    if modo_api(entorno) == "lambda":
        return frozenset({HOST_LAMBDA}), frozenset({origen_lambda(entorno)})
    return HOSTS_PERMITIDOS, ORIGENES_PERMITIDOS


PREFIJO_PUBLICAR = PREFIJO_PDF + "/publicaciones"


def con_credenciales_garmin(metodo, ruta):
    """Las únicas peticiones que reciben el usuario y la contraseña de Garmin en la nube (D5 y D7)."""
    return metodo == "POST" and (ruta == "/api/v1/sync" or ruta == PREFIJO_PUBLICAR
                                 or ruta.startswith(PREFIJO_PUBLICAR + "/"))


RUTA_COMPROBAR_PERSONAL = "/api/v1/garmin-personal/comprobacion"


def con_clave_personal_garmin(metodo, ruta):
    """Las únicas peticiones que reciben la clave personal de Garmin en la nube (spec 0107)."""
    return metodo == "POST" and ruta in ("/api/v1/sync", RUTA_COMPROBAR_PERSONAL)


def solo_desde_el_pc(metodo, ruta):
    """Si la operación toca Garmin, Ollama o subprocesos: en Lambda responde «Solo desde el PC»."""
    if any(ruta == r or ruta.startswith(r + "/") for r in RUTAS_SOLO_PC):
        return True
    # Leer el PDF (D6) y crear o programar sus entrenamientos (D7) ya van también en la nube
    return False


@dataclass(frozen=True)
class Ajustes:
    nivel_log: str = "INFO"

    @classmethod
    def desde_entorno(cls, entorno=None):
        valores = os.environ if entorno is None else entorno
        nivel = (valores.get("GARMIN_API_LOG") or "INFO").strip().upper()
        if nivel not in NIVELES_LOG:
            raise ValueError("GARMIN_API_LOG debe ser DEBUG, INFO, WARNING o ERROR")
        return cls(nivel_log=nivel)
