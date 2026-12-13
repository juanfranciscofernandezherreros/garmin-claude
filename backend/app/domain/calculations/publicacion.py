"""Situación y contenido de una publicación (spec 0099): el estado que se puede afirmar, si cabe reintentar y cuándo
dos publicaciones son la misma sesión.

Puro: no lee, no escribe ni llama fuera. Lo usan el publicador, el repositorio y la lectura del plan.
"""
import hashlib
import json


def situacion(previa):
    """(estado, fase). previa: estado, fase y abandonada."""
    estado, fase = previa["estado"], previa["fase"]
    if estado != "en_progreso" or not previa.get("abandonada"):
        return estado, fase
    if fase == "reservada":  # consta que no se llegó a enviar: la fase «creando» se guarda antes de subir
        return "fallido", "resuelta"
    if fase == "creando":
        return "resultado_desconocido", fase
    return "creado_sin_programar", fase


def fase_anterior(estado, con_id):
    """La fase de una publicación anterior a la 0099: no consta que nada se rechazara (como en la migración)."""
    if estado == "creado_sin_programar":
        return "programando"
    if estado == "resultado_desconocido":
        return "creando"
    if estado == "en_progreso":
        return "programando" if con_id else "creando"
    return "resuelta"


def puede_reprogramar(estado, fase, con_id):
    """Solo si consta que se creó y que no se programó."""
    return estado == "creado_sin_programar" and fase == "creada" and bool(con_id)


def _numero(valor):
    """600, 600.0 y 6e2 son el mismo valor; no se redondea."""
    if valor is None:
        return None
    valor = float(valor)
    return str(int(valor)) if valor.is_integer() else repr(valor)


def _paso(paso):
    if paso["tipo"] == "repeat":
        return ["repeat", int(paso["repeticiones"]), [_paso(p) for p in paso["pasos"]]]
    ritmo = paso.get("ritmo")
    return [paso["tipo"], paso["fin"], _numero(paso.get("valor")),
            [int(ritmo["lento"]), int(ritmo["rapido"])] if ritmo else None]


def huella(contenido):
    """Identidad deportiva de la versión confirmada: deporte y pasos en orden, sin el nombre. Con el usuario y la fecha
    decide si dos publicaciones son la misma sesión."""
    canonico = [contenido["deporte"], [_paso(p) for p in contenido["pasos"]]]
    return hashlib.sha256(json.dumps(canonico, separators=(",", ":")).encode()).hexdigest()
