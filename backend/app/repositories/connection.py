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
from app.domain.identidad import identidad_peticion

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
                con.run("SELECT pg_advisory_unlock_all()")  # ningún candado de sesión pasa a la petición siguiente
                # Spec 0106: ni rol ni usuario de la petición anterior; si quedara algo, se descarta
                if con_rol_runtime():
                    limpia = con.run("SELECT current_user = session_user, "
                                     "coalesce(current_setting('garmin.usuario', true), '') = ''")
                    sana = bool(limpia) and all(limpia[0])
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


# ------------------------------------------------------------------ ámbito del usuario (spec 0106, T014)
ROL_RUNTIME = "garmin_runtime"
_EMPIEZA_TX = re.compile(r"\s*(BEGIN|START\s+TRANSACTION)\b", re.I)
_TERMINA_TX = re.compile(r"\s*(COMMIT|ROLLBACK|END|ABORT)\s*;?\s*$", re.I)


def con_rol_runtime():
    """Si cada transacción asume el rol de ejecución garmin_runtime (sin BYPASSRLS) con el usuario fijado en ella.
    Siempre en la nube (Lambda) y con la base de Amplify; en el PC solo si GARMIN_DB_ROL=garmin_runtime."""
    from app.config import settings as s
    if s.modo_api() == "lambda" or modo() == "amplify":
        return True
    rol = _variable("GARMIN_DB_ROL")
    if rol and rol != ROL_RUNTIME:
        raise PlanError(f"GARMIN_DB_ROL solo admite {ROL_RUNTIME}")
    return rol == ROL_RUNTIME


_ROLES_DISPONIBLES = {}


def asumir_rol(con, rol):
    """`SET LOCAL ROLE rol` si el rol existe y la conexión puede asumirlo. En Amplify, amplify_admin no puede crear
    roles ni cambiar de rol: allí no hay roles de base y la transacción sigue con el usuario fijado y los filtros por
    user_id del código. Se mira una vez por proceso y rol."""
    if rol not in _ROLES_DISPONIBLES:
        filas = con.run("SELECT EXISTS (SELECT 1 FROM pg_roles r WHERE r.rolname = :r "
                        "AND pg_has_role(current_user, r.oid, 'MEMBER'))", r=rol)
        _ROLES_DISPONIBLES[rol] = bool(filas and filas[0][0])
    if _ROLES_DISPONIBLES[rol]:
        con.run(f"SET LOCAL ROLE {rol}")


class ConAmbito:
    """Una conexión en la que cada transacción lleva el usuario y el rol de ejecución (spec 0106, D03).

    Tras cada BEGIN se hace `SET LOCAL ROLE garmin_runtime` y `set_config('garmin.usuario', id, true)`; una consulta
    suelta va en su propia transacción con lo mismo. Nada queda en la sesión: COMMIT o ROLLBACK lo quitan y la
    siguiente transacción lo vuelve a poner. Ante un error, ROLLBACK. Los repositorios la usan igual que la normal.
    """

    def __init__(self, con):
        self._con, self._en_tx, self._usuario = con, False, None

    def _aplicar(self):
        if self._usuario is None:
            self._usuario = _usuario_sin_ambito(self._con)
        asumir_rol(self._con, ROL_RUNTIME)
        self._con.run("SELECT set_config('garmin.usuario', :u, true)", u=str(self._usuario))

    def run(self, sql, **parametros):
        if _EMPIEZA_TX.match(sql):
            self._con.run(sql, **parametros)
            self._en_tx = True
            try:
                self._aplicar()
            except BaseException:
                self._deshacer()
                raise
            return []
        if _TERMINA_TX.match(sql):
            self._en_tx = False
            return self._con.run(sql, **parametros)
        if self._en_tx:
            return self._con.run(sql, **parametros)
        self._con.run("BEGIN")
        try:
            self._aplicar()
            filas = self._con.run(sql, **parametros)
            self._con.run("COMMIT")
            return filas
        except BaseException:
            self._deshacer()
            raise

    def _deshacer(self):
        self._en_tx = False
        try:
            self._con.run("ROLLBACK")
        except Exception:
            pass

    def close(self):
        if self._en_tx:
            self._deshacer()
        self._con.close()


def conectar():
    con = _conjunto.adquirir() if _conjunto else _abrir()
    return ConAmbito(con) if con_rol_runtime() else con


def usuario_actual(con):
    """El id del usuario activo (specs 0057 y 0106). Con una petición en curso, el de su identidad verificada (lo fija
    la entrada de Lambda o el MCP); en la nube no hay otra salida. En el PC, GARMIN_USUARIO o el único usuario."""
    identidad = identidad_peticion()
    if identidad is not None:
        return identidad.user_id
    from app.config import settings as s
    if s.modo_api() == "lambda":
        raise PlanError("la petición no tiene una identidad verificada")
    return _usuario_sin_ambito(con._con if isinstance(con, ConAmbito) else con)


def _usuario_sin_ambito(con):
    """El usuario de la configuración del PC, leído con el rol de la conexión (antes de asumir el de ejecución)."""
    identidad = identidad_peticion()
    if identidad is not None:
        return identidad.user_id
    from app.config import settings as s
    if s.modo_api() == "lambda":
        raise PlanError("la petición no tiene una identidad verificada")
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
