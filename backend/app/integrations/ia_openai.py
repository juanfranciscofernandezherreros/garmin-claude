"""La IA de la nube para leer PDF (spec 0103, D6): la API de OpenAI con el mismo esquema y las mismas instrucciones
que Ollama (ollama_local), para que el importador no note la diferencia.

Solo se usa en la Lambda. La clave la pone el propietario como secreto de Amplify y el puente la pasa solo en
`POST /api/v1/entrenamientos-pdf/interpretar`: vive en una variable de contexto durante esa petición y nunca se
registra. Solo se envía el texto de una casilla. Ni el texto ni la respuesta se escriben en el registro; de un fallo,
solo el código HTTP o el tipo del error.
"""
import contextvars
import copy
import json
import logging
import os
import urllib.error
import urllib.request

from app.domain.identidad import exigir_propietario
from app.integrations.ollama_local import ESQUEMA, INSTRUCCIONES, IaNoDisponible, RespuestaNoValida

log = logging.getLogger("ia")

CLAVE = contextvars.ContextVar("clave_ia", default=None)
URL = "https://api.openai.com/v1/chat/completions"
MODELO_POR_DEFECTO = "gpt-4o-mini"
SEGUNDOS = 60
MAXIMO_RESPUESTA = 1_000_000


def esquema_estricto(esquema=ESQUEMA):
    """El esquema de Ollama en modo estricto de OpenAI: todas las propiedades obligatorias (las opcionales ya admiten
    null o se rellenan con valores vacíos que se quitan después)."""
    def ajustar(nodo):
        if isinstance(nodo, dict):
            if nodo.get("type") == "object" and "properties" in nodo:
                nodo["required"] = list(nodo["properties"])
            for valor in nodo.values():
                ajustar(valor)
        elif isinstance(nodo, list):
            for valor in nodo:
                ajustar(valor)
        return nodo
    return ajustar(copy.deepcopy(esquema))


def _opcionales(original):
    """{nombre de propiedad: obligatoria} de los objetos del esquema original, para limpiar lo que el modo estricto
    obliga a rellenar."""
    return set(original.get("required", []))


def _limpiar(nodo, original=ESQUEMA):
    """Quita los null y las listas de pasos vacías que el modo estricto añade donde Ollama no pondría nada."""
    if isinstance(nodo, list):
        items = original.get("items", {})
        return [_limpiar(x, items) for x in nodo]
    if not isinstance(nodo, dict):
        return nodo
    obligatorias, propiedades = _opcionales(original), original.get("properties", {})
    limpio = {}
    for clave, valor in nodo.items():
        if clave not in obligatorias and (valor is None or (clave == "pasos" and valor == [])):
            continue
        limpio[clave] = _limpiar(valor, propiedades.get(clave, {}))
    return limpio


def _abrir(peticion, segundos):
    return urllib.request.urlopen(peticion, timeout=segundos)  # noqa: S310 — URL fija https


def interpretar(texto, abrir=_abrir):
    """El JSON de las sesiones que hay en el texto de una casilla, como ollama_local.interpretar."""
    exigir_propietario()  # spec 0106: la clave de OpenAI es solo de la cuenta propietaria
    clave = CLAVE.get()
    if not clave:
        raise IaNoDisponible("Falta la clave de OpenAI en producción.")
    cuerpo = json.dumps({
        "model": os.environ.get("GARMIN_OPENAI_MODELO") or MODELO_POR_DEFECTO,
        "temperature": 0,
        "messages": [{"role": "system", "content": INSTRUCCIONES}, {"role": "user", "content": texto}],
        "response_format": {"type": "json_schema",
                            "json_schema": {"name": "sesiones", "strict": True, "schema": esquema_estricto()}},
    }, ensure_ascii=False).encode("utf-8")
    peticion = urllib.request.Request(URL, data=cuerpo, method="POST", headers={
        "Content-Type": "application/json", "Authorization": f"Bearer {clave}"})
    try:
        with abrir(peticion, SEGUNDOS) as respuesta:
            datos = respuesta.read(MAXIMO_RESPUESTA + 1)
    except urllib.error.HTTPError as e:
        log.warning("OpenAI respondió %s", e.code)
        mensaje = {401: "La clave de OpenAI no es válida.", 429: "OpenAI ha limitado el uso o no queda saldo."}
        raise IaNoDisponible(mensaje.get(e.code, "La IA de la nube no está disponible.")) from None
    except (urllib.error.URLError, OSError, ValueError) as e:
        log.warning("OpenAI no responde (%s)", type(e).__name__)
        raise IaNoDisponible("La IA de la nube no está disponible.") from None
    try:
        mensaje = json.loads(datos)["choices"][0]["message"]
        if mensaje.get("refusal"):
            raise ValueError
        resultado = _limpiar(json.loads(mensaje["content"]))
        if not isinstance(resultado, dict) or not isinstance(resultado.get("sesiones"), list):
            raise ValueError
    except (ValueError, KeyError, TypeError, IndexError):
        raise RespuestaNoValida("Respuesta de la IA no válida.") from None
    return resultado
