"""Arranca y cierra los procesos propios de una medición (spec 0096). Si un puerto está ocupado, no se empieza."""
import json
import subprocess
import sys
import time
import urllib.request
from urllib.parse import urlsplit

from . import RAIZ, aislamiento

MODULO = f"{__package__}.hijo"


def pedir(url, metodo="GET", cuerpo=None, cabeceras=None, limite=600):
    """(estado, cabeceras, bytes) de una petición local, con la cabecera que exige la API."""
    if urlsplit(url).hostname not in ("127.0.0.1", "localhost", "::1"):  # spec 0096, P7-B: nunca fuera del equipo
        raise ValueError("las mediciones solo hablan con la API y la web locales")
    datos = None if cuerpo is None else json.dumps(cuerpo, ensure_ascii=False).encode("utf-8")
    peticion = urllib.request.Request(url, data=datos, method=metodo, headers={"X-Notas": "1", **(cabeceras or {})})
    if datos is not None:
        peticion.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(peticion, timeout=limite) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


class Servicios:
    """La API (y, con `dist`, la web) contra el entorno de la instancia. Se usa con `with`."""

    def __init__(self, entorno, dist=None, puerto_api=None, puerto_web=None, lanzar=subprocess.Popen,
                 libre=aislamiento.puerto_libre, limite=120):
        self.entorno, self.dist, self.lanzar, self.libre, self.limite = entorno, dist, lanzar, libre, limite
        self.puerto_api, self.puerto_web = puerto_api, puerto_web
        self.procesos, self.pid_api = [], None

    def __enter__(self):
        self.puerto_api = self.puerto_api or aislamiento.puerto_nuevo()
        if self.dist:
            self.puerto_web = self.puerto_web or aislamiento.puerto_nuevo()
        for puerto in filter(None, (self.puerto_api, self.puerto_web if self.dist else None)):
            if not self.libre(puerto):
                raise aislamiento.SinAislamiento(f"el puerto {puerto} está ocupado: no se mide un programa ajeno")
        try:
            inicio = time.perf_counter()
            web = self._arrancar("web", self.puerto_web, str(self.dist)) if self.dist else None
            api = self._arrancar("api", self.puerto_api)
            self.pid_api = json.loads(api.stdout.readline())["pid"]
            if web:
                self._esperar(web, f"http://127.0.0.1:{self.puerto_web}/", lambda c: b"<div id=" in c)
                self.ms_web = (time.perf_counter() - inicio) * 1000
            self._esperar(api, self.url("/health"), lambda c: json.loads(c).get("status") == "ok")
            self.ms_api = (time.perf_counter() - inicio) * 1000
        except BaseException:
            self.cerrar()
            raise
        return self

    def __exit__(self, *_):
        self.cerrar()

    def url(self, ruta):
        return f"http://127.0.0.1:{self.puerto_api}/api/v1{ruta}"

    def _arrancar(self, *argumentos):
        proceso = self.lanzar([sys.executable, "-m", MODULO, *map(str, argumentos)], cwd=RAIZ, env=self.entorno,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        self.procesos.append(proceso)
        return proceso

    def _esperar(self, proceso, url, valido):
        hasta = time.perf_counter() + self.limite
        while time.perf_counter() < hasta:
            if proceso.poll() is not None:
                raise RuntimeError("el proceso se ha cerrado al arrancar")
            try:
                estado, _, cuerpo = pedir(url, limite=5)
                if estado == 200 and valido(cuerpo):
                    return
            except OSError:
                pass
            time.sleep(0.02)
        raise TimeoutError("el proceso no contesta a tiempo")

    def cerrar(self):
        for proceso in self.procesos:
            if proceso.poll() is None:
                proceso.terminate()
                try:
                    proceso.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    proceso.kill()
                    proceso.wait()
        habia, self.procesos = bool(self.procesos), []
        if habia:
            self._esperar_puertos()

    def _esperar_puertos(self, segundos=15):
        """En Windows el intérprete de .venv es un hijo del que se cierra: el puerto tarda un momento en soltarse."""
        hasta = time.monotonic() + segundos
        puertos = [p for p in (self.puerto_api, self.puerto_web if self.dist else None) if p]
        while not all(self.libre(p) for p in puertos) and time.monotonic() < hasta:
            time.sleep(0.05)
