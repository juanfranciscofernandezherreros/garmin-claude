"""Exportación de los datos propios, por páginas (spec 0106, T050).

La primera página la pide `iniciar()`; las siguientes, `seguir(cursor)`. El cursor es opaco y va firmado (HMAC con una
clave del proceso): lleva la cuenta, la versión de los datos, la posición y su caducidad. Otra cuenta no puede usarlo
(404, como si no existiera); si los datos cambian entre páginas, 409 y se vuelve a empezar; si caduca o el proceso se
reinició, también 409. Nada se guarda fuera de la respuesta: sin ficheros, enlaces ni servicios externos.
"""
import base64
import hashlib
import hmac
import json
import os
import time

from app.domain.errors import Conflicto, NoExiste, ReglaIncumplida
from app.repositories import connection, cuentas

CLAVE = os.urandom(32)
VIDA = 15 * 60  # segundos que vale un cursor
POR_PAGINA = 200
POR_PAGINA_ACTIVIDADES = 50


def _limite(indice):
    return POR_PAGINA_ACTIVIDADES if cuentas.EXPORTABLES[indice][0] == "actividades" else POR_PAGINA


def _usuario():
    con = connection.conectar()
    try:
        return connection.usuario_actual(con)
    finally:
        con.close()


def _firmar(datos):
    cuerpo = base64.urlsafe_b64encode(json.dumps(datos, separators=(",", ":")).encode()).decode().rstrip("=")
    firma = hmac.new(CLAVE, cuerpo.encode(), hashlib.sha256).hexdigest()[:32]
    return f"{cuerpo}.{firma}"


def _abrir(cursor):
    try:
        cuerpo, firma = cursor.rsplit(".", 1)
        if not hmac.compare_digest(hmac.new(CLAVE, cuerpo.encode(), hashlib.sha256).hexdigest()[:32], firma):
            raise ValueError
        return json.loads(base64.urlsafe_b64decode(cuerpo + "=" * (-len(cuerpo) % 4)))
    except (ValueError, TypeError):
        return None


def _pagina(usuario, version_esperada, indice, desde, ahora):
    version, filas = cuentas.version_y_pagina(indice, desde, _limite(indice))
    if version_esperada is not None and version != version_esperada:
        raise Conflicto("Tus datos han cambiado durante la exportación: vuelve a empezarla.")
    tabla = cuentas.EXPORTABLES[indice][0]
    hay_mas = len(filas) > _limite(indice)
    filas = filas[:_limite(indice)]
    siguiente = (indice, desde + len(filas)) if hay_mas else (indice + 1, 0)
    cursor = None
    if siguiente[0] < len(cuentas.EXPORTABLES):
        cursor = _firmar({"u": usuario, "v": version, "i": siguiente[0], "d": siguiente[1], "h": int(ahora) + VIDA})
    return {"tabla": tabla, "filas": filas, "cursor": cursor, "total_tablas": len(cuentas.EXPORTABLES),
            "tabla_numero": indice + 1}


def iniciar(confirmar, ahora=None):
    if confirmar is not True:
        raise ReglaIncumplida("Confirma que quieres exportar tus datos.")
    return _pagina(_usuario(), None, 0, 0, ahora or time.time())


def seguir(cursor, ahora=None):
    ahora = ahora or time.time()
    datos = _abrir(cursor) if isinstance(cursor, str) and len(cursor) <= 2048 else None
    usuario = _usuario()
    if not datos or datos.get("u") != usuario:
        raise NoExiste("Esa exportación no existe.")
    if datos.get("h", 0) < ahora:
        raise Conflicto("La exportación ha caducado: vuelve a empezarla.")
    indice, desde = datos.get("i"), datos.get("d")
    if not (isinstance(indice, int) and 0 <= indice < len(cuentas.EXPORTABLES) and isinstance(desde, int) and desde >= 0):
        raise NoExiste("Esa exportación no existe.")
    return _pagina(usuario, datos["v"], indice, desde, ahora)
