"""Entrada de AWS Lambda para la misma API (spec 0103, decisión D2, T047).

Solo la invoca el puente de Amplify (app/api/v1/[...path]/route.js), con permisos de AWS y después de comprobar la
sesión de la cuenta propietaria. La función no tiene URL pública. El evento es el del puente, no el de API Gateway:

    {"method": "GET", "path": "/api/v1/vistas", "query": "a=1", "headers": {"x-notas": "1"}, "body": "<base64>"}

y la respuesta, {"statusCode", "headers", "body" (base64), "isBase64Encoded": true}. Solo pasan las cabeceras de la
lista; la cookie, la autorización y cualquier otra se descartan. El host lo pone esta entrada (HOST_LAMBDA): las
defensas de la API siguen exigiendo X-Notas y el origen de Amplify. Las respuestas de más de 1 KB van comprimidas
con gzip para no acercarse al límite de 6 MB de Lambda. Ni el cuerpo ni las cabeceras se registran.

Solo en `POST /api/v1/sync` y al publicar entrenamientos el puente añade `credenciales_garmin` (D5 y D7): se separan del
evento antes de construir la petición, no llegan a FastAPI ni a ninguna cabecera y solo las lee la sincronización
de la nube durante esta petición. En cualquier otra ruta, el evento se rechaza. Igual con `clave_personal_garmin`
(spec 0107): solo en `POST /api/v1/sync` y `POST /api/v1/garmin-personal/comprobacion`.

Contrato privado v2 (spec 0106, T017): el evento lleva además `version: 2`, `identidad: {user_id, rol}` (la que el BFF
ha derivado de la sesión validada en servidor), `origen` («web» o «mcp») y `request_id`. Sin ellos se deniega: no hay
usuario por defecto ni vuelta al propietario. Antes de llamar a la API se comprueba la lista positiva de operaciones
(security.autorizar), que los secretos solo lleguen con la cuenta propietaria y, en la base, que la cuenta sigue activa
con ese rol. La identidad se fija en una ContextVar que se restablece en `finally`.
"""
import asyncio
import base64
import binascii
import gzip
import json

import os
import re

from app.api.security import autorizar
from app.config import settings as s
from app.domain.identidad import Identidad, fijar, restablecer
from app.integrations.garmin_personal import CLAVE_PERSONAL
from app.integrations.ia_openai import CLAVE as CLAVE_IA
from app.services.sync_nube import CREDENCIALES

METODOS = frozenset({"GET", "POST", "PUT", "PATCH", "DELETE"})
CABECERAS = frozenset({"x-notas", "origin", "if-none-match", "content-type", "idempotency-key"})
COMPRIMIR_DESDE = 1024
MAXIMO_RESPUESTA = 5_500_000  # por debajo de los 6 MB de Lambda, ya en base64
MAXIMO_PETICION = s.MAXIMO_CUERPO_BYTES
VERSION_EVENTO = 2
ORIGENES = frozenset({"web", "mcp"})
ID_PETICION = re.compile(r"[0-9a-f]{16,64}")


def _respuesta(estado, cabeceras, cuerpo):
    return {"statusCode": estado, "headers": cabeceras, "body": base64.b64encode(cuerpo).decode("ascii"),
            "isBase64Encoded": True}


def _error(estado, codigo, mensaje):
    cuerpo = json.dumps({"code": codigo, "message": mensaje, "request_id": None, "field_errors": None},
                        ensure_ascii=False).encode()
    return _respuesta(estado, {"content-type": "application/json", "cache-control": "no-store"}, cuerpo)


def _maximo(metodo, ruta):
    """El PDF de entrenamientos puede ser mayor que el resto de cuerpos (D6)."""
    return s.MAXIMO_PDF_NUBE_BYTES if (metodo, ruta) == ("POST", s.RUTA_PDF) else MAXIMO_PETICION


def clave_ia(evento, metodo, ruta):
    """La clave de OpenAI si el evento la trae en la única ruta que la admite; None si no trae; False si no vale."""
    clave = evento.get("clave_ia")
    if clave is None:
        return None
    if (metodo, ruta) != ("POST", s.RUTA_PDF) or not isinstance(clave, str) or not 0 < len(clave) <= 512:
        return False
    return clave


def leer_evento(evento):
    """(método, ruta, consulta, cabeceras, cuerpo) del evento del puente, o None si no tiene esa forma."""
    if not isinstance(evento, dict):
        return None
    metodo, ruta, consulta = evento.get("method"), evento.get("path"), evento.get("query") or ""
    cabeceras, cuerpo = evento.get("headers") or {}, evento.get("body")
    if metodo not in METODOS or not isinstance(ruta, str) or not ruta.startswith("/api/v1/"):
        return None
    if "?" in ruta or "#" in ruta or not isinstance(consulta, str) or not isinstance(cabeceras, dict):
        return None
    if not all(isinstance(k, str) and isinstance(v, str) for k, v in cabeceras.items()):
        return None
    if cuerpo is None:
        datos = b""
    elif isinstance(cuerpo, str) and len(cuerpo) <= (_maximo(metodo, ruta) * 4) // 3 + 4:
        try:
            datos = base64.b64decode(cuerpo, validate=True)
        except (binascii.Error, ValueError):
            return None
    else:
        return None
    limpias = {k.lower(): v for k, v in cabeceras.items() if k.lower() in CABECERAS}
    return metodo, ruta, consulta, limpias, datos


async def _llamar(app, metodo, ruta, consulta, cabeceras, datos):
    lista = [(k.encode("latin-1"), v.encode("latin-1")) for k, v in cabeceras.items()]
    lista += [(b"host", s.HOST_LAMBDA.encode()), (b"content-length", str(len(datos)).encode())]
    scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": metodo, "scheme": "https",
             "path": ruta, "raw_path": ruta.encode(), "query_string": consulta.encode("latin-1"), "root_path": "",
             "headers": lista, "client": ("127.0.0.1", 0), "server": (s.HOST_LAMBDA, 443)}
    mensajes, enviado = [], False

    async def recibir():
        nonlocal enviado
        if not enviado:
            enviado = True
            return {"type": "http.request", "body": datos, "more_body": False}
        return {"type": "http.disconnect"}

    async def enviar(mensaje):
        mensajes.append(mensaje)

    await app(scope, recibir, enviar)
    inicio = next(m for m in mensajes if m["type"] == "http.response.start")
    cuerpo = b"".join(m.get("body", b"") for m in mensajes if m["type"] == "http.response.body")
    cabeceras = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in inicio.get("headers", [])}
    return inicio["status"], cabeceras, cuerpo


def credenciales(evento, metodo, ruta):
    """(email, clave) si el evento las trae en la única ruta que las admite; None si no trae; False si no valen."""
    datos = evento.get("credenciales_garmin")
    if datos is None:
        return None
    if not s.con_credenciales_garmin(metodo, ruta) or not isinstance(datos, dict):
        return False
    email, clave = datos.get("email"), datos.get("clave")
    if not (isinstance(email, str) and isinstance(clave, str) and 0 < len(email) <= 320 and 0 < len(clave) <= 256):
        return False
    return email, clave


def clave_personal(evento, metodo, ruta):
    """(clave, caducidad) de la API personal de Garmin si el evento la trae en una ruta que la admite (spec 0107);
    None si no la trae; False si no vale. La caducidad es opcional (AAAA-MM-DD)."""
    datos = evento.get("clave_personal_garmin")
    if datos is None:
        return None
    if not s.con_clave_personal_garmin(metodo, ruta) or not isinstance(datos, dict):
        return False
    clave, caduca = datos.get("clave"), datos.get("caduca")
    if not (isinstance(clave, str) and 0 < len(clave) <= 512):
        return False
    if caduca is not None and not (isinstance(caduca, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", caduca)):
        return False
    return clave, caduca


def identidad_evento(evento):
    """(Identidad, origen) del contrato v2, o None si falta o no es válida. No se corrige ni se completa nada."""
    if evento.get("version") != VERSION_EVENTO or evento.get("origen") not in ORIGENES:
        return None
    if not isinstance(evento.get("request_id"), str) or not ID_PETICION.fullmatch(evento["request_id"]):
        return None
    datos = evento.get("identidad")
    if not isinstance(datos, dict) or set(datos) != {"user_id", "rol"}:
        return None
    try:
        return Identidad(user_id=datos["user_id"], rol=datos["rol"]), evento["origen"]
    except (TypeError, ValueError):
        return None


def _comprobar_en_base(identidad):
    from app.services import cuenta_service
    cuenta_service.comprobar(identidad)


def atender(app, evento, comprobar=_comprobar_en_base):
    """La respuesta de la API al evento del puente. Separada de handler() para probarla sin AWS."""
    peticion = leer_evento(evento)
    if peticion is None:
        return _error(400, "peticion", "Petición no válida.")
    quien = identidad_evento(evento)
    if quien is None:
        return _error(403, "prohibido", "Petición no permitida.")
    identidad, origen = quien
    # Spec 0106 (T043): la función pública (15 s) solo atiende cuentas ordinarias desde la web, sin secretos
    publica = os.environ.get("GARMIN_API_PUBLICO") == "1"
    if publica and (identidad.propietario or origen != "web"):
        return _error(403, "prohibido", "Petición no permitida.")
    if not autorizar(peticion[0], peticion[1], identidad.rol, origen):
        return _error(403, "prohibido", "Petición no permitida.")
    garmin = credenciales(evento, peticion[0], peticion[1])
    ia = clave_ia(evento, peticion[0], peticion[1])
    personal = clave_personal(evento, peticion[0], peticion[1])
    if garmin is False or ia is False or personal is False or (
            (garmin or ia or personal) and (not identidad.propietario or origen != "web")):
        return _error(400, "peticion", "Petición no válida.")
    marca_identidad = fijar(identidad)
    try:
        try:
            comprobar(identidad)
        except Exception:  # cuenta inexistente, suspendida, borrando, otro rol o base caída: no se dice cuál
            return _error(403, "prohibido", "Petición no permitida.")
        marca, marca_ia, marca_personal = CREDENCIALES.set(garmin), CLAVE_IA.set(ia), CLAVE_PERSONAL.set(personal)
        try:
            estado, cabeceras, cuerpo = asyncio.run(_llamar(app, *peticion))
        except UnicodeError:
            return _error(400, "peticion", "Petición no válida.")
        finally:
            CREDENCIALES.reset(marca)
            CLAVE_IA.reset(marca_ia)
            CLAVE_PERSONAL.reset(marca_personal)
    finally:
        restablecer(marca_identidad)
    cabeceras.pop("content-length", None)
    if len(cuerpo) > COMPRIMIR_DESDE and "content-encoding" not in cabeceras:
        cuerpo = gzip.compress(cuerpo, compresslevel=6, mtime=0)
        cabeceras["content-encoding"] = "gzip"
    if len(cuerpo) * 4 // 3 > MAXIMO_RESPUESTA:
        return _error(503, "demasiado_grande", "La respuesta no cabe en la función.")
    return _respuesta(estado, cabeceras, cuerpo)


_app = None


def handler(evento, contexto):  # noqa: ARG001 — firma de Lambda
    global _app
    if _app is None:
        if s.modo_api() != "lambda":
            raise RuntimeError("La entrada de Lambda exige GARMIN_API_MODO=lambda")
        from app.main import app
        from app.repositories import connection
        connection.iniciar_conjunto()
        _app = app
    return atender(_app, evento)
