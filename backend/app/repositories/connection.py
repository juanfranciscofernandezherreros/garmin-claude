"""Conexión a la base PostgreSQL y usuario activo (specs 0089, 0091 y 0103).

Una sola base, en uno de dos modos (GARMIN_DB_MODO, entorno o .env):
- local (por defecto): GARMIN_DB_URL con host de loopback, sin TLS.
- amplify (spec 0103): la base de Amplify del propietario. La credencial es un token temporal que da la CLI de AWS
  (`aws amplifygen3 db token`) al conectar; no se guarda en ningún fichero. Solo hosts `*.db.amplify.app`, con TLS
  verificado (verify-full) con el almacén de certificados del sistema.
Cualquier otro host se rechaza antes de abrir la conexión; no hay otra base de reserva. Ningún error lleva la cadena de
conexión ni el token.
"""
import json
import os
import re
import shutil
import ssl
import subprocess
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote

from app.domain.errors import PlanError

ROOT = Path(__file__).resolve().parents[3]
VARIABLE = "GARMIN_DB_URL"
LOOPBACK = ("localhost", "127.0.0.1", "::1")
MODO = "GARMIN_DB_MODO"
HOST_AMPLIFY = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.db\.amplify\.app")
NOMBRE_AMPLIFY = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,62}")
MARGEN_TOKEN = 300  # segundos antes de caducar en que se pide uno nuevo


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


def modo():
    """«local» o «amplify». Cualquier otro valor se rechaza."""
    valor = (_variable(MODO) or "local").lower()
    if valor not in ("local", "amplify"):
        raise PlanError(f"{MODO} tiene que ser «local» o «amplify»")
    return valor


def _destino_amplify():
    app = _variable("GARMIN_AMPLIFY_APP") or "garmin-claude"
    entorno = _variable("GARMIN_AMPLIFY_ENV") or "production"
    if not (NOMBRE_AMPLIFY.fullmatch(app) and NOMBRE_AMPLIFY.fullmatch(entorno)):
        raise PlanError("GARMIN_AMPLIFY_APP o GARMIN_AMPLIFY_ENV no son válidos")
    return app, entorno


def url_base():
    """La cadena de la base local o, en modo amplify, un identificador sin secretos de la base de Amplify."""
    if modo() == "amplify":
        app, entorno = _destino_amplify()
        return f"amplify://{app}/{entorno}"
    return _variable(VARIABLE)


def es_loopback(host):
    return host.strip("[]").lower() in LOOPBACK


def parametros_conexion(url):
    """Los argumentos de pg8000 para la cadena. Solo loopback, y por eso sin TLS."""
    datos = partes_url(url)
    if not es_loopback(datos["host"]):
        raise PlanError("la base tiene que ser la local (localhost, 127.0.0.1 o ::1): no se conecta a otro host")
    return datos


# ------------------------------------------------------------------ modo amplify (spec 0103, T042)
_token = {"clave": None, "datos": None, "hasta": 0.0}
_cerrojo_token = threading.Lock()


def _pedir_token(app, entorno, ejecutar=None):
    """Pide a la CLI de AWS la conexión y el token. Devuelve (datos de pg8000 sin ssl, segundos de validez)."""
    ejecutar = ejecutar or subprocess.run  # se resuelve al llamar, no al definir: así se puede sustituir
    aws = shutil.which("aws")
    if not aws:
        raise PlanError("falta la CLI de AWS (aws) para conectar con la base de Amplify")
    try:
        r = ejecutar([aws, "amplifygen3", "db", "token", "--app", app, "--env", entorno, "--output", "json"],
                     capture_output=True, text=True, encoding="utf-8", timeout=60)
    except (OSError, subprocess.SubprocessError):
        raise PlanError("no se ha podido pedir el acceso a la base de Amplify a la CLI de AWS") from None
    if r.returncode != 0:  # su salida no se enseña: puede llevar datos de la cuenta
        raise PlanError("la CLI de AWS no ha dado acceso a la base de Amplify: ¿ha caducado la sesión? Ejecuta «aws login»")
    try:
        d = json.loads(r.stdout)
        d = d.get("data", d)
        host, usuario, base, token = d["host"], d["user"], d["database"], d["token"]
        puerto = int(d.get("port", 5432))
        caduca = datetime.fromisoformat(str(d["expiresAt"]).replace("Z", "+00:00"))
    except (ValueError, KeyError, TypeError, AttributeError):
        raise PlanError("la CLI de AWS ha devuelto una respuesta que no se entiende") from None
    if not (isinstance(host, str) and HOST_AMPLIFY.fullmatch(host.lower())):
        raise PlanError("la base de Amplify tiene que estar en *.db.amplify.app: no se conecta a otro host")
    if not all(isinstance(v, str) and v for v in (usuario, base, token)) or not 0 < puerto < 65536:
        raise PlanError("la CLI de AWS ha devuelto una respuesta que no se entiende")
    validez = (caduca - datetime.now(timezone.utc)).total_seconds()
    return {"host": host.lower(), "port": puerto, "user": usuario, "database": base, "password": token}, validez


# Spec 0103, D2 (T049): dentro de Lambda no hay CLI. El token del relé de Postgres se pide a AWS Sign-In con una
# petición firmada (SigV4) con las credenciales del rol de la función, como hace @aws-amplifygen3/db-js. El despliegue
# de Amplify da el relé en AMPLIFY_DATABASE_HOST, _PORT y _NAME, y la rama en AMPLIFY_BACKEND_BRANCH_ARN.
RELE = ("AMPLIFY_DATABASE_HOST", "AMPLIFY_DATABASE_PORT", "AMPLIFY_DATABASE_NAME")
RAMA = "AMPLIFY_BACKEND_BRANCH_ARN"
ARN_RAMA = re.compile(r"arn:aws:amplifygen3:([a-z]{2}(?:-[a-z]+)+-\d):\d{12}:app/[A-Za-z0-9_-]+/environment/"
                      r"[A-Za-z0-9_-]+/branch/[A-Za-z0-9_-]+")
AUDIENCIA = "amplifygen3.amazonaws.com"
USUARIO_RELE = "amplify_admin"


def con_rele():
    """Si el entorno es el de un despliegue de Amplify (Lambda), que pide el token por SigV4 y no por la CLI."""
    return bool(os.environ.get(RELE[0]))


def _firmar_y_enviar(url, cuerpo, region):
    """POST firmado con SigV4 (servicio «signin»). botocore viene con el runtime de Python de Lambda."""
    import urllib.request

    from botocore.auth import SigV4Auth
    from botocore.awsrequest import AWSRequest
    from botocore.session import Session

    credenciales = Session().get_credentials()
    if credenciales is None:
        raise PlanError("la función no tiene credenciales de AWS para pedir acceso a la base de Amplify")
    peticion = AWSRequest(method="POST", url=url, data=cuerpo,
                          headers={"content-type": "application/json", "accept": "application/json"})
    SigV4Auth(credenciales.get_frozen_credentials(), "signin", region).add_auth(peticion)
    abrir = urllib.request.Request(url, data=cuerpo, method="POST", headers=dict(peticion.headers.items()))
    with urllib.request.urlopen(abrir, timeout=20, context=ssl.create_default_context()) as r:  # noqa: S310
        return r.status, r.read(65536)


def _pedir_token_rele(enviar=None):
    """(datos de pg8000 sin ssl, segundos de validez) del relé de Postgres de la rama, por SigV4."""
    enviar = enviar or _firmar_y_enviar
    host, puerto, base = (os.environ.get(n, "").strip() for n in RELE)
    m = ARN_RAMA.fullmatch(os.environ.get(RAMA, "").strip())
    if not m:
        raise PlanError(f"falta {RAMA} o no es el de una rama de Amplify")
    if not HOST_AMPLIFY.fullmatch(host.lower()):
        raise PlanError("la base de Amplify tiene que estar en *.db.amplify.app: no se conecta a otro host")
    if not (puerto.isdigit() and 0 < int(puerto) < 65536) or not NOMBRE_AMPLIFY.fullmatch(base):
        raise PlanError("el relé de la base de Amplify no está bien configurado")
    region = m.group(1)
    cuerpo = json.dumps({"grant_type": "client_credentials", "resource": AUDIENCIA}).encode()
    try:
        estado, respuesta = enviar(f"https://{region}.oauth.signin.aws/v1/token", cuerpo, region)
    except PlanError:
        raise
    except Exception as e:  # el detalle puede llevar datos de la cuenta: solo el tipo
        raise PlanError(f"no se ha podido pedir acceso a la base de Amplify ({type(e).__name__})") from None
    if estado != 200:
        raise PlanError(f"AWS no ha dado acceso a la base de Amplify (estado {estado})")
    try:
        d = json.loads(respuesta)
        token, validez = d["access_token"], d["expires_in"]
    except (ValueError, KeyError, TypeError):
        raise PlanError("AWS ha devuelto una respuesta que no se entiende") from None
    if not (isinstance(token, str) and token) or not (isinstance(validez, (int, float)) and validez > 0):
        raise PlanError("AWS ha devuelto una respuesta que no se entiende")
    datos = {"host": host.lower(), "port": int(puerto), "user": USUARIO_RELE, "database": base, "password": token}
    return datos, float(validez)


def parametros_amplify(ejecutar=None, reloj=time.monotonic, enviar=None):
    """Los argumentos de pg8000 para la base de Amplify, con TLS verificado. El token se reutiliza en memoria hasta
    MARGEN_TOKEN segundos antes de que caduque (sirve para abrir conexiones durante una hora). En el PC lo da la CLI;
    en Lambda (con el relé en el entorno), AWS Sign-In por SigV4."""
    if con_rele():
        clave, pedir = ("rele", os.environ[RELE[0]].strip().lower()), lambda: _pedir_token_rele(enviar)
    else:
        app, entorno = _destino_amplify()
        clave, pedir = (app, entorno), lambda: _pedir_token(app, entorno, ejecutar)
    with _cerrojo_token:
        if _token["clave"] != clave or reloj() >= _token["hasta"]:
            datos, validez = pedir()
            _token.update(clave=clave, datos=datos, hasta=reloj() + max(0.0, validez - MARGEN_TOKEN))
        datos = dict(_token["datos"])
    contexto = ssl.create_default_context()  # verify-full: certificado y nombre del host
    contexto.check_hostname, contexto.verify_mode = True, ssl.CERT_REQUIRED
    return {**datos, "ssl_context": contexto}


def _abrir():
    if modo() == "amplify":
        datos, donde = parametros_amplify(), "la base de Amplify"
    else:
        url = url_base()
        if not url:
            raise PlanError(f"falta {VARIABLE} en .env")
        datos, donde = parametros_conexion(url), "la base local"
    try:
        import pg8000.native
        return pg8000.native.Connection(timeout=20, **datos)
    except Exception as e:  # el texto de la excepción no se muestra: puede llevar datos de la conexión
        raise PlanError(f"no se puede conectar con {donde} ({type(e).__name__})") from None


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
