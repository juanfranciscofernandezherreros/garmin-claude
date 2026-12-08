"""Conexión a la base PostgreSQL local y usuario activo (specs 0089 y 0091).

Una sola base, en este ordenador: GARMIN_DB_URL (entorno o .env) con host de loopback. Cualquier otro host se rechaza
antes de abrir la conexión; no hay otra base de reserva. Ningún error lleva la cadena de conexión.
"""
import os
import re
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


def conectar():
    url = url_base()
    if not url:
        raise PlanError(f"falta {VARIABLE} en .env")
    datos = parametros_conexion(url)
    try:
        import pg8000.native
        return pg8000.native.Connection(timeout=20, **datos)
    except Exception as e:  # el texto de la excepción no se muestra: puede llevar datos de la conexión
        raise PlanError(f"no se puede conectar con la base local ({type(e).__name__})") from None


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
