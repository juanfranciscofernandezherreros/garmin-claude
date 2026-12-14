"""Datos sintéticos de la spec 0100: respuestas del calendario de Garmin. Todo inventado."""
from app.integrations import garmin_entrenamientos as g


def pasos(metros=400):
    return [{"tipo": "interval", "fin": "distance", "valor": metros, "ritmo": None}]


def entrada(fecha, garmin_id=101, programacion_id=501, titulo="Series"):
    """Una entrada del calendario de Garmin."""
    return {"itemType": "workout", "id": programacion_id, "workoutId": garmin_id, "date": fecha, "title": titulo}


def detalle(nombre="Series", contenido=None):
    """El entrenamiento como lo devuelve Garmin, construido con el mismo formato que se sube."""
    return {**g.cuerpo(nombre, contenido or pasos()), "workoutName": nombre}
