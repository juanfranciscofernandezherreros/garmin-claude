"""Crear en Garmin la sesión revisada (spec 0098): solo con confirmación y sin repetir nunca una subida.

La acción se apunta en la base antes de llamar a Garmin. Subir y programar son dos llamadas sueltas: si la segunda falla
queda «creado_sin_programar»; si no se sabe cómo acabó la primera, «resultado_desconocido». Una clave repetida solo
devuelve lo que ya está guardado.
"""
import logging

from app.domain.errors import Conflicto, NoExiste, ReglaIncumplida
from app.integrations import garmin_entrenamientos as g
from app.services.importador_pdf_entrenamientos import presentar

log = logging.getLogger(__name__)

MENSAJES = {
    "programado": "Creado en Garmin Connect y programado en la fecha elegida.",
    "creado_sin_programar": "Creado en Garmin Connect, pero no se ha podido programar. Mira el calendario de Garmin "
                            "Connect y, si no está, reintenta la programación; no lo vuelvas a crear.",
    "resultado_desconocido": "No se sabe si Garmin lo ha creado. Míralo en Garmin Connect antes de volver a intentarlo.",
    "fallido": "No se ha creado nada en Garmin Connect.",
}


class NoCompatible(Exception):
    """La sesión interpretada no se puede publicar."""


def _resultado(clave, estado, fecha):
    return {"idempotencyKey": str(clave), "estado": estado, "fechaProgramada": fecha, "mensaje": MENSAJES[estado]}


class Publicador:
    def __init__(self, repo, garmin=None):
        self.repo, self.garmin = repo, garmin or g.Garmin()

    def _guardado(self, clave, peticion, previa):
        if previa["sesion_id"] != str(peticion.sesionId):
            raise Conflicto("Esta clave ya se usó con otra sesión.")
        estado = previa["estado"]
        if estado == "en_progreso":
            if not previa["abandonada"]:
                raise Conflicto("La publicación sigue en curso. Espera un momento.")
            # Se quedó a medias (reinicio): no se vuelve a subir. Con identificador consta que se creó.
            estado = "creado_sin_programar" if previa["garmin_workout_id"] else "resultado_desconocido"
            self.repo.marcar_publicacion(clave, estado)
        return _resultado(clave, estado, previa["fecha_programada"])

    def publicar(self, clave, peticion):
        if peticion.confirmada is not True:
            raise ReglaIncumplida("Falta la confirmación: no se ha creado nada.")
        self.repo.limpiar()
        previa = self.repo.buscar_publicacion(clave)
        if previa:
            return self._guardado(clave, peticion, previa)
        sesion = self.repo.leer_sesion(peticion.importacionId, peticion.sesionId)
        if not sesion:
            raise NoExiste("La sesión no existe o la importación ha caducado. Vuelve a cargar el PDF.")
        if not presentar(sesion)["compatible"]:
            raise NoCompatible("Esta sesión no se puede crear en Garmin.")
        entrenamiento = peticion.entrenamiento.model_dump(mode="json")
        fecha = entrenamiento["fecha"]
        if not self.repo.reservar_publicacion(clave, peticion.sesionId, fecha):
            previa = self.repo.buscar_publicacion(clave)
            if previa:
                return self._guardado(clave, peticion, previa)
            raise Conflicto("Esta sesión ya se ha enviado a Garmin. Míralo en Garmin Connect.")
        estado, identificador = self._enviar(clave, entrenamiento)
        self.repo.marcar_publicacion(clave, estado, identificador)
        return _resultado(clave, estado, fecha)

    def reprogramar(self, clave):
        """Vuelve a poner en el calendario lo que se creó sin programar. Nunca sube nada."""
        previa = self.repo.buscar_publicacion(clave)
        if not previa:
            raise NoExiste("No consta esa publicación.")
        estado, identificador, fecha = previa["estado"], previa["garmin_workout_id"], previa["fecha_programada"]
        if estado == "programado":
            return _resultado(clave, estado, fecha)
        if estado == "en_progreso":
            if not previa["abandonada"]:
                raise Conflicto("La publicación sigue en curso. Espera un momento.")
            estado = "creado_sin_programar" if identificador else "resultado_desconocido"
            self.repo.marcar_publicacion(clave, estado)
        if estado != "creado_sin_programar" or not identificador or not self.repo.reservar_programacion(clave):
            raise Conflicto("Aquí no hay nada que programar. Míralo en Garmin Connect.")
        estado = "creado_sin_programar"
        try:
            self.garmin.programar(self.garmin.conectar(), identificador, fecha)
            estado = "programado"
        except Exception as e:  # noqa: BLE001 — solo el tipo: el detalle puede llevar datos
            log.warning("No se ha podido programar en Garmin (%s)", type(e).__name__)
        self.repo.marcar_publicacion(clave, estado)
        return _resultado(clave, estado, fecha)

    def _enviar(self, clave, entrenamiento):
        try:
            api = self.garmin.conectar()
        except g.SinSesion:
            return "fallido", None
        try:
            identificador = self.garmin.subir(api, entrenamiento["nombre"], entrenamiento["pasos"])
        except g.Rechazado:
            return "fallido", None
        except Exception as e:  # noqa: BLE001 — solo el tipo: el detalle puede llevar datos
            log.warning("Subida a Garmin sin resultado conocido (%s)", type(e).__name__)
            return "resultado_desconocido", None
        if not identificador:
            return "resultado_desconocido", None
        self.repo.guardar_identificador(clave, identificador)
        try:
            self.garmin.programar(api, identificador, entrenamiento["fecha"])
        except Exception as e:  # noqa: BLE001
            log.warning("No se ha podido programar en Garmin (%s)", type(e).__name__)
            return "creado_sin_programar", identificador
        return "programado", identificador
