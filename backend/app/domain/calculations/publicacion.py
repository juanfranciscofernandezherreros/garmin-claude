"""Situación de una publicación guardada (spec 0099): el estado que se puede afirmar y si cabe reintentar.

Puro: no lee, no escribe ni llama fuera. Lo usan el publicador y la lectura del plan.
"""


def situacion(previa):
    """(estado, fase). previa: estado, fase (None en una publicación anterior a la 0099), abandonada y con_id."""
    estado, fase = previa["estado"], previa.get("fase")
    if estado != "en_progreso" or not previa.get("abandonada"):
        return estado, fase
    if fase == "reservada":  # consta que no se llegó a enviar: la fase «creando» se guarda antes de subir
        return "fallido", "resuelta"
    if fase == "creando":
        return "resultado_desconocido", fase
    if fase is None:  # anterior a la 0099: no se sabe si llegó a programarse
        return ("creado_sin_programar", "programando") if previa.get("con_id") else ("resultado_desconocido", "creando")
    return "creado_sin_programar", fase


def puede_reprogramar(estado, fase, con_id):
    """Solo si consta que se creó y que no se programó. None: publicación anterior, como en la 0098."""
    return estado == "creado_sin_programar" and fase in ("creada", None) and bool(con_id)
