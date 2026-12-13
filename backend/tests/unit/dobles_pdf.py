"""Dobles para las pruebas de la spec 0098: la IA, el repositorio en memoria y Garmin. Todo inventado."""
import uuid

from app.domain.calculations.publicacion import huella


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

    def _leida(self, p):
        return dict(p, abandonada=p["estado"] == "en_progreso" and self.abandonada,
                    con_id=bool(p["garmin_workout_id"]))

    def buscar_publicacion(self, clave):
        p = self.publicaciones.get(str(clave))
        return self._leida(p) if p else None

    def reservar_publicacion(self, clave, sesion_id, fecha, contenido):
        vivas = [p for p in self.publicaciones.values() if p["estado"] != "fallido"]
        for p in vivas:
            if p["fecha_programada"] == str(fecha) and huella(p["contenido"]) == huella(contenido):
                return self._leida(p)
        if str(clave) in self.publicaciones or any(p["sesion_id"] == str(sesion_id) for p in vivas):
            return False
        self.publicaciones[str(clave)] = {
            "idempotency_key": str(clave), "sesion_id": str(sesion_id), "estado": "en_progreso", "fase": "reservada",
            "garmin_workout_id": None, "fecha_programada": str(fecha), "contenido": contenido,
            "id_sesion_plan": str(uuid.uuid4()), "intento": 0}
        return True

    def _transicion(self, clave, intento, desde=None, **cambios):
        p = self.publicaciones[str(clave)]
        if p["estado"] != "en_progreso" or p["intento"] != intento or desde not in (None, p["fase"]):
            return False
        p.update({k: v for k, v in cambios.items() if v is not None})
        return True

    def marcar_fase(self, clave, intento, fase, desde):
        return self._transicion(clave, intento, desde, fase=fase)

    def guardar_identificador(self, clave, intento, identificador):
        return self._transicion(clave, intento, "creando", fase="creada", garmin_workout_id=str(identificador))

    def cerrar_abandonada(self, clave, intento, desde, estado, fase):
        return self.abandonada and self._transicion(clave, intento, desde, estado=estado, fase=fase)

    def marcar_publicacion(self, clave, intento, estado, identificador=None, fase="resuelta"):
        return self._transicion(clave, intento, estado=estado, fase=fase,
                                garmin_workout_id=str(identificador) if identificador else None)

    def reservar_programacion(self, clave, intento):
        p = self.publicaciones[str(clave)]
        if (p["estado"], p["fase"], p["intento"]) != ("creado_sin_programar", "creada", intento):
            return None
        p.update(estado="en_progreso", intento=intento + 1)
        return p["intento"]

    def listar_pendientes(self):
        return [self._leida(p) for p in self.publicaciones.values()
                if p["estado"] not in ("programado", "fallido")]


class ClienteGarmin:
    """Lo que devolvería garminconnect. Apunta cada llamada; `fallos` decide cuál lanza."""

    def __init__(self, **fallos):
        self.fallos, self.subidas, self.programadas = fallos, [], []

    def upload_workout(self, cuerpo):
        self.subidas.append(cuerpo)
        if "subir" in self.fallos:
            raise self.fallos["subir"]
        return {"workoutId": 4242}

    def schedule_workout(self, identificador, fecha):
        self.programadas.append((identificador, fecha))
        if "programar" in self.fallos:
            raise self.fallos["programar"]
