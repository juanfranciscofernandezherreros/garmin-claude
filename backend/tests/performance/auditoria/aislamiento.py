"""Aislamiento de las mediciones (spec 0096, T004): si algo no es seguro, no se empieza.

Una base desechable propia, en un puerto que no es el de la base del usuario, con una marca al azar que se comprueba
antes de usarla. El entorno de los procesos se construye de cero (sin las cadenas ni los tokens heredados) y un
vigilante impide abrir .env, .garmin_tokens y data/ o conectar fuera de este ordenador. No importa nada de `app`.
"""
import contextlib
import os
import secrets
import shutil
import socket
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

from backend.tests.integration import pg_efimero

from . import RAIZ

LOCAL = "127.0.0.1"
PUERTOS_VEDADOS = frozenset({5432, 5180, 5182})  # la base y el dashboard del usuario
BASE_DATOS = "auditoria"
USUARIO, OTRO = "prueba", "otro"
NOMBRES_VEDADOS = frozenset({".env", ".garmin_tokens"})
# Lo único que se hereda: lo que necesita Windows para arrancar un programa
HEREDADAS = ("SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "COMSPEC", "PATH", "PATHEXT", "TEMP", "TMP", "USERPROFILE",
             "APPDATA", "LOCALAPPDATA", "PROGRAMFILES", "PROGRAMFILES(X86)", "NUMBER_OF_PROCESSORS", "HOME", "PG_BIN")


class SinAislamiento(RuntimeError):
    """Falta una garantía: no se mide."""


# ------------------------------------------------------------------ comprobaciones
def comprobar_url(url, puerto):
    """La cadena tiene que ser la de nuestra instancia. Los mensajes no la repiten."""
    if not url:
        raise SinAislamiento("no hay cadena de la base de prueba")
    partes = urlsplit(url)
    if partes.hostname != LOCAL:
        raise SinAislamiento("la base de prueba tiene que estar en 127.0.0.1")
    if partes.port in PUERTOS_VEDADOS or partes.port is None:
        raise SinAislamiento("ese puerto es del dashboard o de la base del usuario")
    if partes.port != puerto:
        raise SinAislamiento("el puerto no es el de la instancia creada")
    if partes.path != f"/{BASE_DATOS}":
        raise SinAislamiento("el nombre de la base no es el de prueba")


def puerto_libre(puerto):
    with socket.socket() as s:
        try:
            s.bind((LOCAL, puerto))
        except OSError:
            return False
    return True


def puerto_nuevo():
    for _ in range(20):
        with socket.socket() as s:
            s.bind((LOCAL, 0))
            puerto = s.getsockname()[1]
        if puerto not in PUERTOS_VEDADOS:
            return puerto
    raise SinAislamiento("no se encuentra un puerto libre")


def entorno_sintetico(url, tokens, heredado=None):
    """El entorno completo de un proceso de medición. Nada de GARMIN* ni PG* heredado."""
    heredado = os.environ if heredado is None else heredado
    entorno = {k: v for k, v in heredado.items() if k.upper() in HEREDADAS}
    entorno.update({
        "GARMIN_DB_URL": url, "GARMIN_USUARIO": USUARIO, "GARMINTOKENS": str(tokens),
        "PYTHONPATH": os.pathsep.join([str(RAIZ), str(RAIZ / "backend")]),
        "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1",
    })
    return entorno


# ------------------------------------------------------------------ vigilante del proceso
_vigilando = False
_instalado = False


def ruta_vedada(ruta):
    if not isinstance(ruta, (str, bytes, os.PathLike)):
        return False
    ruta = Path(os.fsdecode(ruta))
    if ruta.name.lower() in NOMBRES_VEDADOS:
        return True
    absoluta = Path(os.path.abspath(ruta))
    return absoluta.is_relative_to(RAIZ / "data")


def _es_local(host):
    if isinstance(host, bytes):
        host = host.decode("ascii", "replace")
    return host in (None, "", "localhost", "::1") or str(host).startswith("127.")


def _vigilante(evento, args):
    if not _vigilando:
        return
    if evento == "open" and ruta_vedada(args[0]):
        raise SinAislamiento("las mediciones no abren ficheros privados")
    if evento == "socket.connect" and isinstance(args[1], tuple):
        host, puerto = args[1][0], args[1][1]
        if not _es_local(host):
            raise SinAislamiento("las mediciones no salen de este ordenador")
        if puerto == 5432:
            raise SinAislamiento("las mediciones no conectan con la base del usuario")
    if evento == "socket.getaddrinfo" and not _es_local(args[0]):
        raise SinAislamiento("las mediciones no resuelven nombres de fuera")


def vigilar(activo=True):
    """Activa el vigilante en este proceso (el gancho de auditoría de Python no se puede quitar, solo apagar)."""
    global _vigilando, _instalado
    if activo and not _instalado:
        sys.addaudithook(_vigilante)
        _instalado = True
    _vigilando = activo


@contextlib.contextmanager
def vigilado():
    antes = _vigilando
    vigilar(True)
    try:
        yield
    finally:
        vigilar(antes)


# ------------------------------------------------------------------ la instancia
class Instancia:
    """Un PostgreSQL desechable y comprobado. Se usa con `with`; al salir se para y se borra."""

    def __init__(self, orden=pg_efimero._orden, programa=pg_efimero._programa):
        self._orden, self._programa = orden, programa
        self.carpeta = self.puerto = self.url = self.marca = None
        self._arrancada = False

    def __enter__(self):
        try:
            self._crear()
        except BaseException:
            self.cerrar()
            raise
        return self

    def __exit__(self, *_):
        self.cerrar()

    def _crear(self):
        programas = {n: self._programa(n) for n in ("initdb", "pg_ctl", "psql")}
        if not all(programas.values()):
            raise SinAislamiento("faltan los programas de PostgreSQL: no se puede crear la base de prueba")
        self._pg_ctl, self._psql = programas["pg_ctl"], programas["psql"]
        self.carpeta = Path(tempfile.mkdtemp(prefix="garmin-claude-aud-"))
        (self.carpeta / "tokens").mkdir()
        datos = self.carpeta / "datos"
        self.puerto = puerto_nuevo()
        self._orden(programas["initdb"], "-D", str(datos), "-U", "postgres", "-A", "trust", "-E", "UTF8", "--locale=C")
        self._orden(self._pg_ctl, "-D", str(datos), "-o", f"-p {self.puerto} -h {LOCAL}",
                    "-l", str(self.carpeta / "registro"), "-w", "start")
        self._arrancada = True
        self.marca = secrets.token_hex(16)
        self.psql("-c", f"CREATE DATABASE {BASE_DATOS}", base="postgres")
        self.psql("-f", str(pg_efimero.ESQUEMA))
        self.psql("-c", f"CREATE TABLE public.marca_auditoria (valor text); "
                        f"INSERT INTO public.marca_auditoria VALUES ('{self.marca}'); "
                        f"INSERT INTO garmin.users (username) VALUES ('{USUARIO}'), ('{OTRO}')")
        self.url = f"postgresql://postgres:sin-clave@{LOCAL}:{self.puerto}/{BASE_DATOS}"
        self.verificar()

    def psql(self, *argumentos, base=BASE_DATOS):
        self._orden(self._psql, "-h", LOCAL, "-p", str(self.puerto), "-U", "postgres", "-v", "ON_ERROR_STOP=1",
                    "-d", base, *argumentos)

    def conectar(self):
        import pg8000.native
        comprobar_url(self.url, self.puerto)
        return pg8000.native.Connection(user="postgres", password="sin-clave", host=LOCAL, port=self.puerto,
                                        database=BASE_DATOS, timeout=600)

    def verificar(self):
        """La base a la que se llega es la que se acaba de crear."""
        comprobar_url(self.url, self.puerto)
        con = self.conectar()
        try:
            filas = con.run("SELECT valor FROM public.marca_auditoria")
        except Exception as e:
            raise SinAislamiento(f"no se puede comprobar la marca de la instancia ({type(e).__name__})") from None
        finally:
            con.close()
        if filas != [[self.marca]]:
            raise SinAislamiento("la marca de la base no es la de esta instancia")

    def entorno(self):
        return entorno_sintetico(self.url, self.carpeta / "tokens")

    @contextlib.contextmanager
    def activa(self):
        """Dentro del bloque, este proceso solo ve la base de prueba y está vigilado."""
        self.verificar()
        antes = dict(os.environ)
        nuevo = self.entorno()
        os.environ.clear()
        os.environ.update(nuevo)
        try:
            with vigilado():
                yield self
        finally:
            os.environ.clear()
            os.environ.update(antes)

    def cerrar(self):
        """Para solo lo que ha arrancado y borra solo su carpeta."""
        try:
            if self._arrancada:
                self._arrancada = False
                self._orden(self._pg_ctl, "-D", str(self.carpeta / "datos"), "-m", "immediate", "-w", "stop")
        finally:
            if self.carpeta:
                shutil.rmtree(self.carpeta, ignore_errors=True)
