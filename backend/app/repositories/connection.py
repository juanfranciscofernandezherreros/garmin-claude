"""Conexión a la base elegida en .env y usuario activo (spec 0089, T029): lo que hacía plan_bd.py.

TLS siempre salvo en loopback (spec 0088). Ningún error lleva la cadena de conexión.
"""
import os
import re
import ssl
import sys
from pathlib import Path
from urllib.parse import unquote

from app.domain.errors import PlanError

ROOT = Path(__file__).resolve().parents[3]
CERTIFICADO = ROOT / "certs" / "supabase-ca.crt"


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


def _contexto_tls():
    if CERTIFICADO.exists():
        return ssl.create_default_context(cafile=str(CERTIFICADO))
    # Sin el certificado de Supabase la conexión va cifrada, pero no se comprueba quién está al otro lado
    # (lo mismo que psql sin sslmode=verify-full). Se avisa para que no pase inadvertido.
    if not getattr(_contexto_tls, "avisado", False):
        _contexto_tls.avisado = True
        print(f"Aviso: sin {CERTIFICADO.relative_to(ROOT).as_posix()} la conexión va cifrada pero sin verificar "
              "el certificado del servidor.", file=sys.stderr)
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx


LOOPBACK = ("localhost", "127.0.0.1", "::1")


def url_base():
    """La cadena de la base elegida en .env (spec 0088): GARMIN_DB_URL manda; si no está, SUPABASE_DB_URL."""
    return _variable("GARMIN_DB_URL") or _variable("SUPABASE_DB_URL")


def es_loopback(host):
    return host.strip("[]").lower() in LOOPBACK


def destino():
    """«local» o «Supabase», para los mensajes. Nunca lleva la cadena."""
    url = url_base()
    try:
        return "local" if url and es_loopback(partes_url(url)["host"]) else "Supabase"
    except PlanError:
        return "Supabase"


def parametros_conexion(url):
    """Los argumentos de pg8000 para la cadena: TLS siempre, salvo en loopback (spec 0088)."""
    datos = partes_url(url)
    datos["ssl_context"] = None if es_loopback(datos["host"]) else _contexto_tls()
    return datos


def conectar():
    url = url_base()
    if not url:
        raise PlanError("falta GARMIN_DB_URL (o SUPABASE_DB_URL) en .env")
    datos = parametros_conexion(url)
    sitio = "la base local" if datos["ssl_context"] is None else "Supabase"
    try:
        import pg8000.native
        return pg8000.native.Connection(timeout=20, **datos)
    except Exception as e:  # el texto de la excepción no se muestra: puede llevar datos de la conexión
        raise PlanError(f"no se puede conectar con {sitio} ({type(e).__name__})") from None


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
        raise PlanError(f"no se puede leer el usuario ({type(e).__name__}); ¿falta aplicar db/0057_usuarios.sql?") from None
    if not filas:
        raise PlanError("GARMIN_USUARIO no es ningún usuario de Supabase" if nombre else "no hay ningún usuario en Supabase")
    if len(filas) > 1:
        raise PlanError("hay varios usuarios: indica cuál con GARMIN_USUARIO en .env")
    return filas[0][0]
