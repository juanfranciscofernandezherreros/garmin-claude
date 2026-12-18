"""Subir y programar un entrenamiento de carrera revisado (spec 0098). No lo envía al reloj.

Usa los tokens que ya gestiona garmin_auth; nada de aquí se expone ni se registra. Cada operación se llama una sola vez:
si no se sabe cómo ha terminado, quien llama no la repite.
"""
import logging
from datetime import date

from app.domain.identidad import exigir_propietario
from app.integrations import garmin_client

log = logging.getLogger(__name__)

_TIPOS = {"warmup": (1, 1), "cooldown": (2, 2), "interval": (3, 3), "recovery": (4, 4)}  # (id, orden de Garmin)
_FINES = {"lap.button": (1, 1), "time": (2, 2), "distance": (3, 3)}
_CARRERA = {"sportTypeId": 1, "sportTypeKey": "running", "displayOrder": 1}


class SinSesion(Exception):
    """No se ha podido abrir la sesión de Garmin: no se ha escrito nada."""


class Rechazado(Exception):
    """Garmin ha contestado que no: se sabe que no se ha creado."""


def _ejecutable(paso, orden, hijo=None):
    tipo, posicion = _TIPOS[paso["tipo"]]
    fin, posicion_fin = _FINES[paso["fin"]]
    ritmo = paso.get("ritmo")
    datos = {
        "type": "ExecutableStepDTO", "stepOrder": orden,
        "stepType": {"stepTypeId": tipo, "stepTypeKey": paso["tipo"], "displayOrder": posicion},
        "endCondition": {"conditionTypeId": fin, "conditionTypeKey": paso["fin"], "displayOrder": posicion_fin,
                         "displayable": True},
        "targetType": {"workoutTargetTypeId": 6, "workoutTargetTypeKey": "pace.zone", "displayOrder": 6} if ritmo else
                      {"workoutTargetTypeId": 1, "workoutTargetTypeKey": "no.target", "displayOrder": 1},
    }
    if paso.get("valor") is not None:
        datos["endConditionValue"] = float(paso["valor"])
    if ritmo:  # Garmin pide m/s: el ritmo lento es el límite inferior
        datos["targetValueOne"], datos["targetValueTwo"] = 1000 / ritmo["lento"], 1000 / ritmo["rapido"]
    if hijo is not None:
        datos["childStepId"] = hijo
    return datos


def _segundos(paso):
    if paso["tipo"] == "repeat":
        return paso["repeticiones"] * sum(_segundos(p) for p in paso["pasos"])
    if paso["fin"] == "time":
        return paso["valor"]
    if paso["fin"] == "distance":
        ritmo = paso.get("ritmo")
        # Sin ritmo en el PDF no se inventa cuánto se tarda
        return paso["valor"] / 1000 * (ritmo["lento"] + ritmo["rapido"]) / 2 if ritmo else 0
    return 0


def construir(nombre, pasos):
    """El RunningWorkout de garminconnect con los pasos ya validados (diccionarios de schemas/entrenamientos_pdf)."""
    from garminconnect.workout import RunningWorkout, WorkoutSegment
    convertidos, orden, grupo = [], 0, 0
    for paso in pasos:
        orden += 1
        if paso["tipo"] != "repeat":
            convertidos.append(_ejecutable(paso, orden))
            continue
        grupo += 1
        cabeza, dentro = orden, []
        for hijo in paso["pasos"]:
            orden += 1
            dentro.append(_ejecutable(hijo, orden, hijo=grupo))
        convertidos.append({
            "type": "RepeatGroupDTO", "stepOrder": cabeza, "childStepId": grupo,
            "stepType": {"stepTypeId": 6, "stepTypeKey": "repeat", "displayOrder": 6},
            "numberOfIterations": paso["repeticiones"], "workoutSteps": dentro,
            "endCondition": {"conditionTypeId": 7, "conditionTypeKey": "iterations", "displayOrder": 7,
                             "displayable": False},
            "endConditionValue": float(paso["repeticiones"]), "smartRepeat": False,
        })
    return RunningWorkout(
        workoutName=nombre, estimatedDurationInSecs=int(sum(_segundos(p) for p in pasos)),
        workoutSegments=[WorkoutSegment(segmentOrder=1, sportType=_CARRERA, workoutSteps=convertidos)])


def _rechazo(error):
    """Si el error de una llamada ya hecha demuestra que Garmin no ha hecho nada: una respuesta 4xx, el límite de
    peticiones o la sesión rechazada. Un fallo al leer la respuesta (ValueError, TypeError, KeyError) no lo demuestra."""
    from garminconnect import GarminConnectAuthenticationError, GarminConnectTooManyRequestsError
    if isinstance(error, (GarminConnectAuthenticationError, GarminConnectTooManyRequestsError)):
        return True
    estado = getattr(getattr(error, "response", None), "status_code", None)
    return isinstance(estado, int) and 400 <= estado < 500 and estado != 408


def _identificador(respuesta):
    """El identificador del entrenamiento creado, o None si la respuesta no lo trae de forma legible."""
    valor = respuesta.get("workoutId") if isinstance(respuesta, dict) else None
    if isinstance(valor, int) and not isinstance(valor, bool) and valor > 0:
        return valor
    if isinstance(valor, str) and valor.isascii() and valor.isdigit() and int(valor) > 0:
        return valor
    return None


def cuerpo(nombre, pasos):
    """Lo que se envía a Garmin. Si el PDF no da ningún tiempo, va sin duración estimada."""
    datos = construir(nombre, pasos).to_dict()
    if not datos["estimatedDurationInSecs"]:
        del datos["estimatedDurationInSecs"]
    return datos


class Garmin:
    """Las tres operaciones que necesita la publicación. En las pruebas se sustituye entera."""

    def conectar(self):
        exigir_propietario()  # spec 0106
        try:
            return garmin_client.conectar()
        except Exception:  # noqa: BLE001 — el detalle puede llevar datos de la cuenta
            raise SinSesion from None

    def subir(self, api, nombre, pasos):
        """Sube el entrenamiento y devuelve su identificador, o None si no se sabe cuál es; Rechazado si consta que no
        se creó."""
        try:
            datos = cuerpo(nombre, pasos)
        except Exception:  # noqa: BLE001 — antes de enviar: no se ha creado nada
            raise Rechazado from None
        try:
            respuesta = api.upload_workout(datos)
        except Exception as e:
            if _rechazo(e):
                raise Rechazado from None
            raise
        return _identificador(respuesta)

    def programar(self, api, identificador, fecha):
        """Rechazado si consta que no se programó; con cualquier otro error no se sabe (spec 0099)."""
        try:  # lo que la librería validaría antes de enviar
            date.fromisoformat(str(fecha))
            if int(str(identificador)) <= 0:
                raise ValueError
        except ValueError:
            raise Rechazado from None
        try:
            api.schedule_workout(identificador, str(fecha))
        except Exception as e:
            if _rechazo(e):
                raise Rechazado from None
            raise


class GarminNube(Garmin):
    """En producción (spec 0103, D7): la misma sesión que sincronizar, con el usuario y la contraseña que el puente
    pasa solo en las rutas de publicar. Si no se puede abrir, SinSesion: no se crea nada y no se reintenta."""

    def conectar(self):
        from app.services import sync_nube
        exigir_propietario()  # spec 0106
        try:
            return sync_nube.abrir_sesion(garmin_client.conectar_con_clave)
        except Exception as e:  # noqa: BLE001 — Frenar o ErrorSincronizacion: mensajes fijos, sin datos
            log.warning("Sin sesión de Garmin en la nube (%s)", type(e).__name__)
            raise SinSesion from None

