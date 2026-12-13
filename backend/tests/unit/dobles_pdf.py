"""Dobles para las pruebas de la spec 0098: la IA, el repositorio en memoria y Garmin. Todo inventado."""
import uuid


def paso(tipo, fin, valor, evidencia, **extra):
    return {"tipo": tipo, "fin": fin, "valor": valor, "evidencia": evidencia, **extra}


def sesion(nombre, pasos, **extra):
    return {"nombre": nombre, "deporte": "carrera", "estructura_compatible": True, "ambiguo": False, "pasos": pasos,
            **extra}


SERIES_IA = sesion("Series", [{"tipo": "repeat", "repeticiones": 6, "evidencia": "6 x 400 m", "pasos": [
    paso("interval", "distance", 400, "400 m"), paso("recovery", "time", 90, "rec 90 seg")]}])
RODAJE_IA = sesion("Rodaje", [paso("interval", "time", 2400, "40 min")])


def ia(texto):
    """Responde según el texto de la casilla, como lo haría el modelo."""
    if "Series" in texto:
        return {"sesiones": [SERIES_IA]}
    if "Rodaje" in texto:
        return {"sesiones": [RODAJE_IA]}
    return {"sesiones": []}


class RepoMemoria:
    """El mismo contrato que app/repositories/entrenamientos_pdf, para un solo usuario."""

    def __init__(self):
        self.importaciones, self.publicaciones, self.abandonada = {}, {}, False

    def limpiar(self):
        pass

    def guardar_importacion(self, sesiones):
        clave = str(uuid.uuid4())
        self.importaciones[clave] = {s["id"]: dict(s) for s in sesiones}
        return clave, "2099-01-01T00:00:00Z"

    def leer_sesion(self, importacion_id, sesion_id):
        return self.importaciones.get(str(importacion_id), {}).get(str(sesion_id))

    def buscar_publicacion(self, clave):
        p = self.publicaciones.get(str(clave))
        return dict(p, abandonada=p["estado"] == "en_progreso" and self.abandonada) if p else None

    def reservar_publicacion(self, clave, sesion_id, fecha):
        if str(clave) in self.publicaciones or any(
                p["sesion_id"] == str(sesion_id) and p["estado"] != "fallido" for p in self.publicaciones.values()):
            return False
        self.publicaciones[str(clave)] = {"sesion_id": str(sesion_id), "estado": "en_progreso",
                                          "garmin_workout_id": None, "fecha_programada": str(fecha)}
        return True

    def guardar_identificador(self, clave, identificador):
        self.publicaciones[str(clave)]["garmin_workout_id"] = str(identificador)

    def reservar_programacion(self, clave):
        p = self.publicaciones[str(clave)]
        if p["estado"] != "creado_sin_programar" or not p["garmin_workout_id"]:
            return False
        p["estado"] = "en_progreso"
        return True

    def marcar_publicacion(self, clave, estado, identificador=None):
        p = self.publicaciones[str(clave)]
        if p["estado"] == "en_progreso":
            p["estado"] = estado
            p["garmin_workout_id"] = str(identificador) if identificador else p["garmin_workout_id"]


class ClienteGarmin:
    """Lo que devolvería garminconnect. Apunta cada llamada; `fallos` decide cuál lanza."""

    def __init__(self, **fallos):
        self.fallos, self.subidas, self.programadas = fallos, [], []

    def upload_running_workout(self, workout):
        self.subidas.append(workout.to_dict())
        if "subir" in self.fallos:
            raise self.fallos["subir"]
        return {"workoutId": 4242}

    def schedule_workout(self, identificador, fecha):
        self.programadas.append((identificador, fecha))
        if "programar" in self.fallos:
            raise self.fallos["programar"]
