"""Registro del backend sin secretos (spec 0089, T005). Oculta cadenas de conexión aunque se intenten escribir."""
import logging
import re

PATRON_CADENA = re.compile(r"(postgres(?:ql)?://[^:/\s]+:)[^@\s]*@", re.IGNORECASE)


def redactar(texto):
    return PATRON_CADENA.sub(r"\1***@", str(texto))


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
