"""Configuración del backend (spec 0089, T005). Solo lee el entorno; no guarda ni muestra secretos."""
import os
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
NIVELES_LOG = frozenset({"DEBUG", "INFO", "WARNING", "ERROR"})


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
