"""Registro del backend sin secretos (spec 0089, T005). Oculta cadenas de conexión aunque se intenten escribir."""
import logging
import re

PATRON_CADENA = re.compile(r"(postgres(?:ql)?://[^:/\s]+:)[^@\s]*@", re.IGNORECASE)
# Spec 0106 (T046): ni correos ni direcciones IP en los registros, aunque lleguen dentro de un mensaje
PATRON_CORREO = re.compile(r"[^\s@<>()\[\]\"',;:]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
PATRON_IP = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"
                       r"|(?<![\w:])(?:[0-9a-f]{1,4}:){7}[0-9a-f]{1,4}(?![\w:])"
                       r"|(?<![\w:])(?:[0-9a-f]{1,4}:)*[0-9a-f]{0,4}::(?:[0-9a-f]{1,4}:)*[0-9a-f]{0,4}(?![\w:])",
                       re.IGNORECASE)


def redactar(texto):
    texto = PATRON_CADENA.sub(r"\1***@", str(texto))
    return PATRON_IP.sub("[ip]", PATRON_CORREO.sub("[correo]", texto))


class FiltroSinSecretos(logging.Filter):
    def filter(self, registro):
        registro.msg = redactar(registro.getMessage())
        registro.args = ()
        return True


def configurar(nivel="INFO"):
    logger = logging.getLogger("garmin.api")
    logger.setLevel(nivel)
    if not any(isinstance(f, FiltroSinSecretos) for f in logger.filters):
        logger.addFilter(FiltroSinSecretos())
    return logger
