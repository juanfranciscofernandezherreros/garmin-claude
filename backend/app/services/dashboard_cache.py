"""Lo último leído, para no recalcular ni reenviar si nada ha cambiado (spec 0090; en la API desde la 0091).

La marca es un valor al azar de cada lectura: no sale de los datos. También cambia con el día y cuando cambian los
ficheros del programa, y entonces la respuesta lo avisa en capabilities.reiniciar (spec 0063).
"""
import logging
import secrets
import threading
import time
from datetime import date, datetime
from pathlib import Path

from app.services import vistas_service

log = logging.getLogger("garmin.api")

ROOT = Path(__file__).resolve().parents[3]


def codigo_en_disco():
    """Qué versión de los ficheros del programa hay en el disco."""
    ficheros = sorted([*(ROOT / "backend" / "app").rglob("*.py"),
                       *(p for p in (ROOT / "frontend" / "src").rglob("*") if p.is_file()),
                       *(p for p in (ROOT / "ui").glob("*") if p.is_file())])
    return tuple((p.name, p.stat().st_mtime_ns) for p in ficheros)


class HuellaDeCodigo:
    """`codigo_en_disco` sin repetir el escaneo en cada petición (spec 0096, P13).

    Reutiliza el último resultado hasta `intervalo` segundos: un fichero cambiado, añadido o borrado se nota como mucho
    pasado ese tiempo (el aviso de reiniciar, que no es crítico, llega con ese retraso). Una lectura fresca
    (`olvidar`) fuerza el escaneo. `escaneos` cuenta los que se han hecho de verdad.
    """

    def __init__(self, escanear=codigo_en_disco, intervalo=2.0, reloj=time.monotonic):
        self.escanear, self.intervalo, self.reloj = escanear, intervalo, reloj
        self.escaneos, self._valor, self._hasta = 0, None, 0.0
        self._cerrojo = threading.Lock()

    def olvidar(self):
        with self._cerrojo:
            self._hasta = 0.0

    def __call__(self):
        with self._cerrojo:
            ahora = self.reloj()
            if self._valor is None or ahora >= self._hasta:
                self._valor, self._hasta = self.escanear(), ahora + self.intervalo
                self.escaneos += 1
            return self._valor


class _Entrada:
    """Lo último leído para una cuenta: su clave, su respuesta, sus vistas, sus fichas y su marca (ETag)."""
    __slots__ = ("clave", "datos", "vistas", "fichas", "filas", "marca", "usada")

    def __init__(self):
        self.clave = self.datos = self.vistas = self.fichas = self.filas = self.marca = None
        self.usada = 0.0


class CacheDashboard:
    """Spec 0106 (T028): una entrada por cuenta, nunca compartida. La cuenta es la de la huella (su primer valor es el
    usuario, leído con el contexto de la petición); sin huella no hay caché. Como mucho `maximo` cuentas en memoria
    (se va la usada hace más tiempo) y cada entrada caduca a los `caduca` segundos sin usarse. La marca es al azar en
    cada lectura y por cuenta: un ETag de una cuenta no sirve para otra."""

    def __init__(self, construir, huella=None, codigo=None, hoy=date.today, maximo=16, caduca=900.0,
                 reloj=time.monotonic):
        """construir() da la respuesta del dashboard. Sin huella no hay caché: se lee cada vez."""
        codigo = HuellaDeCodigo() if codigo is None else codigo
        self.construir, self.huella, self.codigo, self.hoy = construir, huella, codigo, hoy
        self.maximo, self.caduca, self.reloj = maximo, caduca, reloj
        self.al_arrancar = codigo()
        self._cerrojo = threading.RLock()  # la construcción redirige la salida estándar: de una en una
        self._entradas = {}

    @property
    def marca(self):  # compatibilidad: la marca de la última entrada usada
        with self._cerrojo:
            if not self._entradas:
                return None
            return max(self._entradas.values(), key=lambda e: e.usada).marca

    def olvidar(self):
        with self._cerrojo:
            self._entradas.clear()

    def _entrada(self, ambito):
        ahora = self.reloj()
        for clave in [k for k, e in self._entradas.items() if ahora - e.usada > self.caduca]:
            del self._entradas[clave]
        entrada = self._entradas.get(ambito)
        if entrada is None:
            while len(self._entradas) >= self.maximo:
                del self._entradas[min(self._entradas, key=lambda k: self._entradas[k].usada)]
            entrada = self._entradas[ambito] = _Entrada()
        entrada.usada = ahora
        return entrada

    def _al_dia(self, fresco):
        if fresco and hasattr(self.codigo, "olvidar"):
            self.codigo.olvidar()  # «fresco» no se fía de lo guardado, tampoco de la marca de código
        cambiado = self.codigo() != self.al_arrancar
        huella = None if self.huella is None else self.huella()
        ambito = huella[0] if isinstance(huella, tuple) and huella else None
        entrada = _Entrada() if huella is None else self._entrada(ambito)
        clave = None if huella is None else (self.hoy().isoformat(), cambiado, huella)
        if fresco or clave is None or clave != entrada.clave:
            datos = self.construir()
            if cambiado:
                datos = datos.model_copy(update={"capabilities": {**datos.capabilities, "reiniciar": True}})
            entrada.clave, entrada.datos, entrada.vistas, entrada.fichas, entrada.filas = clave, datos, None, None, None
            entrada.marca = None if clave is None else f'"{secrets.token_hex(8)}"'
        return entrada

    def dashboard(self, fresco=False, conocida=None):
        """(marca, respuesta) o (marca, None) si quien pregunta ya tiene esa versión."""
        with self._cerrojo:
            e = self._al_dia(fresco)
            if not fresco and e.marca and conocida == e.marca:
                return e.marca, None
            return e.marca, e.datos

    def vistas(self):
        """(marca, vistas calculadas de lo mismo que da dashboard())."""
        with self._cerrojo:
            e = self._al_dia(False)  # la página pide las dos cosas a la vez: nunca vistas de una lectura vieja
            self._calcular_vistas(e)
            return e.marca, e.vistas

    @staticmethod
    def _calcular_vistas(e):
        """Las vistas sin la ficha de cada actividad (spec 0096, P33): van aparte, se piden al abrir una."""
        if e.vistas is None:
            d = e.datos
            momento = datetime.now().astimezone()
            if d.plan is None or d.estado_datos != "completo":  # spec 0106: nada que calcular
                e.fichas = {}
                e.vistas = {"version": vistas_service.VERSION, "generated_at": momento.isoformat(timespec="seconds"),
                            "today": momento.date().isoformat(), "views": None, "estado_datos": d.estado_datos,
                            "estado_plan": d.estado_plan, "parciales": None}
                try:  # spec 0106 (P6): actividades y báscula, que no dependen del plan
                    parciales, e.filas = vistas_service.parciales(momento.date().isoformat())
                except Exception as ex:  # noqa: BLE001 — sin parciales, el panel vacío de siempre
                    log.warning("No se pudieron calcular las vistas parciales (%s)", type(ex).__name__)
                    return
                actividad = parciales["actividad"]
                e.fichas = actividad["detalle"]
                parciales["actividad"] = {k: v for k, v in actividad.items() if k != "detalle"}
                e.vistas["parciales"] = parciales
                return
            vistas = vistas_service.componer(d.data, d.details, d.plan, momento, getattr(d, "sesiones", None))
            actividad = vistas["views"]["actividad"]
            e.fichas = actividad["detalle"]
            vistas["views"]["actividad"] = {k: v for k, v in actividad.items() if k != "detalle"}
            e.vistas = vistas

    def filas(self):
        """Las actividades del usuario: las del panel o, sin plan, las de las vistas parciales (spec 0106, P6)."""
        with self._cerrojo:
            e = self._al_dia(False)
            if e.datos.plan is None or e.datos.estado_datos != "completo":
                self._calcular_vistas(e)
                return e.filas or []
            return e.datos.data

    def ficha(self, actividad_id):
        """(marca, ficha de la actividad) o (marca, None) si no existe o no es de esta cuenta."""
        with self._cerrojo:
            e = self._al_dia(False)
            self._calcular_vistas(e)
            return e.marca, e.fichas.get(str(actividad_id))
