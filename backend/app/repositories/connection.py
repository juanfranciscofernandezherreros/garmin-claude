"""Conexión a la base PostgreSQL local y usuario activo (specs 0089 y 0091).

Una sola base, en este ordenador: GARMIN_DB_URL (entorno o .env) con host de loopback. Cualquier otro host se rechaza
antes de abrir la conexión; no hay otra base de reserva. Ningún error lleva la cadena de conexión.
"""
import os
import re
import threading
import time
from pathlib import Path
from urllib.parse import unquote

from app.domain.errors import PlanError

ROOT = Path(__file__).resolve().parents[3]
VARIABLE = "GARMIN_DB_URL"
LOOPBACK = ("localhost", "127.0.0.1", "::1")


def _variable(nombre):
    if os.environ.get(nombre):
        return os.environ[nombre].strip()
    env = ROOT / ".env"
    if env.exists():
        for linea in env.read_text(encoding="utf-8-sig").splitlines():
            if linea.strip().startswith(nombre + "="):
                return linea.split("=", 1)[1].strip().strip('"')
    return ""


def partes_url(url):
    """Separa la cadena de conexión. No usa urlsplit: una contraseña con «#», «/» o «?» lo rompe."""
    m = re.fullmatch(r"postgres(?:ql)?://([^:@/]+):(.*)@(\[[^\]@/]+\]|[^@/:?\[\]]+)(?::(\d+))?(?:/([^?]*))?(?:\?.*)?", url)
    if not m:
        raise PlanError("la cadena de la base no tiene la forma postgresql://usuario:contraseña@host:puerto/base")
    usuario, clave, host, puerto, base = m.groups()
    return {"user": unquote(usuario), "password": unquote(clave), "host": host.strip("[]"),
            "port": int(puerto or 5432), "database": base or "postgres"}


def url_base():
    """La cadena de la base local."""
    return _variable(VARIABLE)


def es_loopback(host):
    return host.strip("[]").lower() in LOOPBACK


def parametros_conexion(url):
    """Los argumentos de pg8000 para la cadena. Solo loopback, y por eso sin TLS."""
    datos = partes_url(url)
    if not es_loopback(datos["host"]):
        raise PlanError("la base tiene que ser la local (localhost, 127.0.0.1 o ::1): no se conecta a otro host")
    return datos


def _abrir():
    url = url_base()
    if not url:
        raise PlanError(f"falta {VARIABLE} en .env")
    datos = parametros_conexion(url)
    try:
        import pg8000.native
        return pg8000.native.Connection(timeout=20, **datos)
    except Exception as e:  # el texto de la excepción no se muestra: puede llevar datos de la conexión
        raise PlanError(f"no se puede conectar con la base local ({type(e).__name__})") from None


# ------------------------------------------------------------------ reutilización (spec 0096, P12)
class Prestada:
    """Una conexión del conjunto: se usa igual que la normal y `close()` la devuelve, no la cierra."""

    def __init__(self, conjunto, con):
        self._conjunto, self._con = conjunto, con

    def run(self, *args, **kwargs):
        if self._con is None:
            raise PlanError("la conexión ya se ha devuelto")
        return self._con.run(*args, **kwargs)

    def close(self):
        con, self._con = self._con, None
        if con is not None:
            self._conjunto.devolver(con)


class Conjunto:
    """Conexiones reutilizables y acotadas, solo para la API (un proceso largo). No añade ninguna dependencia.

    Cada préstamo es de una sola petición: al devolverla se hace ROLLBACK (lo que quedara a medias se deshace, como al
    cerrar) y, si eso falla, se descarta. Una conexión que lleva más de `caduca` segundos libre se comprueba (SELECT 1) antes de prestarla. Sin libres se espera
    `espera` segundos y se falla con un error claro. `usuario_actual` sigue leyéndose en cada uso: nada de un usuario
    queda en la conexión.
    """

    def __init__(self, abrir=_abrir, maximo=4, espera=5.0, caduca=30.0, reloj=time.monotonic):
        self.abrir, self.maximo, self.espera, self.caduca, self.reloj = abrir, maximo, espera, caduca, reloj
        self._libres, self._en_uso, self._cerrado = [], 0, False
        self._aviso = threading.Condition()
        self.estadisticas = {"abiertas": 0, "reutilizadas": 0, "descartadas": 0, "esperas_agotadas": 0}

    def adquirir(self):
        limite = self.reloj() + self.espera
        with self._aviso:
            while True:
                if self._cerrado:
                    raise PlanError("el conjunto de conexiones está cerrado")
                while self._libres:
                    con, desde = self._libres.pop()
                    if self.reloj() - desde < self.caduca or self._viva(con):
                        self._en_uso += 1
                        self.estadisticas["reutilizadas"] += 1
                        return Prestada(self, con)
                    self._descartar(con)
                if self._en_uso < self.maximo:
                    self._en_uso += 1  # el sitio se reserva antes de abrir, fuera del cerrojo
                    break
                restante = limite - self.reloj()
                if restante <= 0:
                    self.estadisticas["esperas_agotadas"] += 1
                    raise PlanError("no hay conexiones libres con la base local: inténtalo de nuevo")
                self._aviso.wait(restante)
        try:
            con = self.abrir()
        except BaseException:
            with self._aviso:
                self._en_uso -= 1
                self._aviso.notify()
            raise
        self.estadisticas["abiertas"] += 1
        return Prestada(self, con)

    @staticmethod
    def _viva(con):
        try:
            con.run("SELECT 1")
            return True
        except Exception:
            return False

    def _descartar(self, con):
        self.estadisticas["descartadas"] += 1
        try:
            con.close()
        except Exception:
            pass

    def devolver(self, con):
        sana = not self._cerrado
        if sana:
            try:
                con.run("ROLLBACK")
            except Exception:
                sana = False
        with self._aviso:
            self._en_uso -= 1
            if sana:
                self._libres.append((con, self.reloj()))
            self._aviso.notify()
        if not sana:
            self._descartar(con)

    def cerrar(self):
        with self._aviso:
            self._cerrado = True
            libres, self._libres = self._libres, []
            self._aviso.notify_all()
        for con, _ in libres:
            self._descartar(con)


_conjunto = None


def iniciar_conjunto(**opciones):
    """La API lo llama al arrancar. Las órdenes de consola no lo usan: cada una abre y cierra las suyas."""
    global _conjunto
    if _conjunto is None:
        _conjunto = Conjunto(**opciones)
    return _conjunto


def cerrar_conjunto():
    global _conjunto
    conjunto, _conjunto = _conjunto, None
    if conjunto:
        conjunto.cerrar()


def conectar():
    return _conjunto.adquirir() if _conjunto else _abrir()


def usuario_actual(con):
    """El id del usuario activo (spec 0057). Todavía no hay inicio de sesión: es GARMIN_USUARIO o, si no está,
    el único usuario que haya. Cuando haya login, solo cambia esta función."""
    nombre = _variable("GARMIN_USUARIO")
    try:
        if nombre:
            filas = con.run("SELECT id FROM garmin.users WHERE username = :n", n=nombre)
        else:
            filas = con.run("SELECT id FROM garmin.users ORDER BY id LIMIT 2")
    except Exception as e:
        raise PlanError(f"no se puede leer el usuario ({type(e).__name__}); ¿falta aplicar backend/db/schema.sql?") from None
    if not filas:
        raise PlanError("GARMIN_USUARIO no es ningún usuario de la base" if nombre else "no hay ningún usuario en la base")
    if len(filas) > 1:
        raise PlanError("hay varios usuarios: indica cuál con GARMIN_USUARIO en .env")
    return filas[0][0]
