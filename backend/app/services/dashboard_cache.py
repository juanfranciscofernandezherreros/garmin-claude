"""Lo último leído, para no recalcular ni reenviar si nada ha cambiado (spec 0090; en la API desde la 0091).

La marca es un valor al azar de cada lectura: no sale de los datos. También cambia con el día y cuando cambian los
ficheros del programa, y entonces la respuesta lo avisa en capabilities.reiniciar (spec 0063).
"""
import secrets
import threading
from datetime import date, datetime
from pathlib import Path

from app.services import vistas_service

ROOT = Path(__file__).resolve().parents[3]


def codigo_en_disco():
    """Qué versión de los ficheros del programa hay en el disco."""
    ficheros = sorted([*(ROOT / "backend" / "app").rglob("*.py"),
                       *(p for p in (ROOT / "frontend" / "src").rglob("*") if p.is_file()),
                       *(p for p in (ROOT / "ui").glob("*") if p.is_file())])
    return tuple((p.name, p.stat().st_mtime_ns) for p in ficheros)


class CacheDashboard:
    def __init__(self, construir, huella=None, codigo=codigo_en_disco, hoy=date.today):
        """construir() da la respuesta del dashboard. Sin huella no hay caché: se lee cada vez."""
        self.construir, self.huella, self.codigo, self.hoy = construir, huella, codigo, hoy
        self.al_arrancar = codigo()
        self._cerrojo = threading.RLock()  # la construcción redirige la salida estándar: de una en una
        self._olvidar()

    def _olvidar(self):
        self._clave = self._datos = self._vistas = self.marca = None

    def olvidar(self):
        with self._cerrojo:
            self._olvidar()

    def _al_dia(self, fresco):
        cambiado = self.codigo() != self.al_arrancar
        clave = None if self.huella is None else (self.hoy().isoformat(), cambiado, self.huella())
        if fresco or clave is None or clave != self._clave:
            datos = self.construir()
            if cambiado:
                datos = datos.model_copy(update={"capabilities": {**datos.capabilities, "reiniciar": True}})
            self._clave, self._datos, self._vistas = clave, datos, None
            self.marca = None if clave is None else f'"{secrets.token_hex(8)}"'

    def dashboard(self, fresco=False, conocida=None):
        """(marca, respuesta) o (marca, None) si quien pregunta ya tiene esa versión."""
        with self._cerrojo:
            self._al_dia(fresco)
            if not fresco and self.marca and conocida == self.marca:
                return self.marca, None
            return self.marca, self._datos

    def vistas(self):
        """(marca, vistas calculadas de lo mismo que da dashboard())."""
        with self._cerrojo:
            self._al_dia(False)  # la página pide las dos cosas a la vez: nunca vistas de una lectura vieja
            if self._vistas is None:
                d = self._datos
                self._vistas = vistas_service.componer(d.data, d.details, d.plan, datetime.now().astimezone())
            return self.marca, self._vistas
