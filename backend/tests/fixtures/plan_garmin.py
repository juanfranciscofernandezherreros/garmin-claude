"""Datos sintéticos de la spec 0100: sesiones del plan, copia de Garmin y respuestas de su calendario. Todo inventado."""
import uuid

from app.integrations import garmin_entrenamientos as g

DESDE, HASTA = "2099-03-01", "2099-03-28"


def pasos(metros=400):
    return [{"tipo": "interval", "fin": "distance", "valor": metros, "ritmo": None}]


def local(fecha, titulo="Series", garmin_id=None, contenido=None, estado="programado", cancelada=False):
    return {"id": str(uuid.uuid4()), "fecha": fecha, "titulo": titulo, "deporte": "carrera",
            "pasos": pasos() if contenido is None else contenido, "garmin_id": garmin_id, "estado": estado,
            "cancelada": cancelada}


def remota(fecha, titulo="Series", garmin_id="101", contenido=None, presente=True, programacion_id="501",
           sin_pasos=False):
    cuerpo = None if sin_pasos else (pasos() if contenido is None else contenido)
    return {"id": str(uuid.uuid4()), "identidad": f"w:{garmin_id}:{fecha}", "garmin_id": garmin_id,
            "programacion_id": programacion_id, "fecha": fecha, "titulo": titulo, "deporte": "carrera",
            "pasos": cuerpo, "estado_detalle": "incompleto" if cuerpo is None else "completo", "presente": presente}


def entrada(fecha, garmin_id=101, programacion_id=501, titulo="Series"):
    """Una entrada del calendario de Garmin."""
    return {"itemType": "workout", "id": programacion_id, "workoutId": garmin_id, "date": fecha, "title": titulo}


def detalle(nombre="Series", contenido=None):
    """El entrenamiento como lo devuelve Garmin, construido con el mismo formato que se sube."""
    return {**g.cuerpo(nombre, contenido or pasos()), "workoutName": nombre}
