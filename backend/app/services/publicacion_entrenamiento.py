"""Crear en Garmin la sesión revisada (specs 0098 y 0099): solo con confirmación y sin repetir nunca una subida.

La acción y la versión definitiva se guardan en la base antes de llamar a Garmin, y la fase se apunta antes de cada
llamada. Subir y programar son dos llamadas sueltas: si la segunda falla queda «creado_sin_programar»; si no se sabe
cómo acabó la primera, «resultado_desconocido». Solo se reintenta la programación cuando consta que no se programó. Una
clave repetida solo devuelve lo que ya está guardado. Consultar no escribe ni llama a Garmin.
"""
import logging

from app.domain.calculations.publicacion import puede_reprogramar, situacion
from app.domain.errors import Conflicto, NoExiste, ReglaIncumplida
from app.domain.identidad import exigir_propietario
from app.integrations import garmin_entrenamientos as g
from app.services.importador_pdf_entrenamientos import presentar

log = logging.getLogger(__name__)

MENSAJES = {
    "en_progreso": "La publicación sigue en curso. No la vuelvas a crear.",
    "programado": "Creado en Garmin Connect y programado en la fecha elegida.",
    "creado_sin_programar": "Creado en Garmin Connect, pero no se ha podido programar. Mira el calendario de Garmin "
                            "Connect y, si no está, reintenta la programación; no lo vuelvas a crear.",
    "resultado_desconocido": "No se sabe si Garmin lo ha creado. Míralo en Garmin Connect antes de volver a intentarlo.",
    "fallido": "No se ha creado nada en Garmin Connect.",
}
PROGRAMACION_INCIERTA = ("Creado en Garmin Connect. No se sabe si llegó a programarse: míralo en el calendario de "
                         "Garmin Connect y no lo vuelvas a crear.")
DUPLICADA_PROGRAMADA = "Ya tienes esta sesión en esa fecha. No se ha enviado nada."
DUPLICADA_SIN_PROGRAMAR = ("Ya creaste esta sesión para esa fecha y falta programarla: reinténtalo en «Publicaciones "
                           "pendientes». No se ha enviado nada.")
DUPLICADA_SIN_CONFIRMAR = ("Hay un envío sin confirmar de esta sesión. Revisa Garmin Connect antes de continuar. No se "
                           "ha enviado nada.")
DUPLICADA_EN_CURSO = ("Esta sesión se está enviando. Mírala en «Publicaciones pendientes» y actualiza el estado. No "
                      "se ha enviado nada más.")
REPETIDA = ("Hay otra publicación igual para ese día. No se reintenta: revisa las dos en el calendario de Garmin "
            "Connect.")
SIN_CONFIRMACION = ("No se ha podido guardar el resultado en este ordenador. No repitas la creación: míralo en Garmin "
                    "Connect.")


class NoCompatible(Exception):
    """La sesión interpretada no se puede publicar."""


def _resultado(clave, estado, fecha, fase=None, con_id=False, id_sesion_plan=None, aviso=None, repetida=False):
    puede = puede_reprogramar(estado, fase, con_id)
    sin_saber = estado == "creado_sin_programar" and fase == "programando"
    if sin_saber:
        mensaje = PROGRAMACION_INCIERTA
    else:
        mensaje = REPETIDA if puede and repetida else MENSAJES[estado]
    return {"idempotencyKey": str(clave), "estado": estado, "fechaProgramada": fecha, "mensaje": mensaje,
            "idSesionPlan": id_sesion_plan, "puedeReprogramar": puede and aviso is None and not repetida,
            "aviso": aviso, "incierta": sin_saber or estado == "resultado_desconocido", "duplicada": False}


def _duplicada(clave, existente):
    """La misma sesión ya está publicada o en camino: se dice cómo está, sin su clave y sin enviar nada."""
    estado, fase = situacion(existente)
    if estado == "en_progreso":
        mensaje = DUPLICADA_EN_CURSO
    elif estado == "programado":
        mensaje = DUPLICADA_PROGRAMADA
    elif puede_reprogramar(estado, fase, existente["con_id"]):
        mensaje = REPETIDA if existente.get("repetida") else DUPLICADA_SIN_PROGRAMAR
    else:
        mensaje = DUPLICADA_SIN_CONFIRMAR
    resultado = _resultado(clave, estado, existente["fecha_programada"], fase,
                           id_sesion_plan=existente["id_sesion_plan"])
    resultado.update(mensaje=mensaje, duplicada=True)
    return resultado


class Publicador:
    def __init__(self, repo, garmin=None):
        self.repo, self.garmin = repo, garmin or g.Garmin()

    def _cerrar_abandonada(self, clave, previa):
        """(estado, fase), o None si la operación ha cambiado mientras tanto. Lo que se quedó a medias (reinicio) se
        cierra sin volver a enviar nada."""
        estado, fase = situacion(previa)
        if previa["estado"] == "en_progreso" and previa["abandonada"] and previa["id_sesion_plan"]:
            if not self.repo.cerrar_abandonada(clave, previa["intento"], previa["fase"], estado, fase):
                return None
        return estado, fase

    def _guardado(self, clave, peticion, previa):
        if previa["sesion_id"] != str(peticion.sesionId):
            raise Conflicto("Esta clave ya se usó con otra sesión.")
        if previa.get("contenido") is not None:
            pedido = peticion.entrenamiento.model_dump(mode="json")
            fecha = pedido.pop("fecha")
            if fecha != previa["fecha_programada"] or pedido != previa["contenido"]:
                raise Conflicto("Esta clave ya se usó con otra versión de la sesión. No se ha cambiado nada.")
        if previa["estado"] == "en_progreso" and not previa["abandonada"]:
            raise Conflicto("La publicación sigue en curso. Espera un momento.")
        cerrada = self._cerrar_abandonada(clave, previa)
        if cerrada is None:  # otra petición se ha adelantado: se enseña lo que haya ahora
            previa = self.repo.buscar_publicacion(clave)
            cerrada = situacion(previa)
            if cerrada[0] == "en_progreso":
                raise Conflicto("La publicación sigue en curso. Espera un momento.")
        estado, fase = cerrada
        return _resultado(clave, estado, previa["fecha_programada"], fase, previa["con_id"], previa["id_sesion_plan"],
                          repetida=previa.get("repetida", False))

    def publicar(self, clave, peticion):
        exigir_propietario()  # spec 0106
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
        contenido = peticion.entrenamiento.model_dump(mode="json")
        fecha = contenido.pop("fecha")
        reserva = self.repo.reservar_publicacion(clave, peticion.sesionId, fecha, contenido)
        if reserva is not True:
            previa = self.repo.buscar_publicacion(clave)
            if previa:
                return self._guardado(clave, peticion, previa)
            if reserva:
                return _duplicada(clave, reserva)
            raise Conflicto("Esta sesión ya se ha enviado a Garmin. Míralo en Garmin Connect.")
        guardada = self.repo.buscar_publicacion(clave)  # se envía la revisión guardada, no la recibida
        intento = guardada["intento"]
        estado, fase, identificador = self._enviar(clave, intento, guardada["contenido"], fecha)
        return self._anotar(clave, intento, estado, fase, identificador, fecha, guardada["id_sesion_plan"])

    def reprogramar(self, clave):
        """Vuelve a poner en el calendario lo que se creó sin programar. Nunca sube nada."""
        exigir_propietario()  # spec 0106
        previa = self.repo.buscar_publicacion(clave)
        if not previa:
            raise NoExiste("No consta esa publicación.")
        identificador, fecha = previa["garmin_workout_id"], previa["fecha_programada"]
        id_plan = previa["id_sesion_plan"]
        if previa["estado"] == "en_progreso" and not previa["abandonada"]:
            raise Conflicto("La publicación sigue en curso. Espera un momento.")
        cerrada = self._cerrar_abandonada(clave, previa)
        if cerrada is None:
            raise Conflicto("La publicación ha cambiado mientras tanto. Mira cómo está antes de reintentar.")
        estado, fase = cerrada
        if estado == "programado":
            return _resultado(clave, estado, fecha, id_sesion_plan=id_plan)
        intento = None
        if id_plan and puede_reprogramar(estado, fase, identificador):
            intento = self.repo.reservar_programacion(clave, previa["intento"])
        if intento is None:
            raise Conflicto(REPETIDA if previa.get("repetida") else
                            "Aquí no hay nada que programar. Míralo en Garmin Connect.")
        estado, fase = "creado_sin_programar", "creada"
        try:
            api = self.garmin.conectar()
        except g.SinSesion:
            api = None
        if api is not None:
            if not self.repo.marcar_fase(clave, intento, "programando", "creada"):
                raise Conflicto("La publicación ya no está en curso. Míralo en Garmin Connect.")
            estado, fase = self._programar(api, identificador, fecha)
        return self._anotar(clave, intento, estado, fase, None, fecha, id_plan, identificador)

    def pendientes(self):
        """Lo que queda por resolver, para recuperarlo tras recargar. Solo lectura local."""
        exigir_propietario()  # spec 0106
        salida = []
        for previa in self.repo.listar_pendientes():
            estado, fase = situacion(previa)
            if estado in ("programado", "fallido"):
                continue
            contenido = previa["contenido"]
            resultado = _resultado(previa["idempotency_key"], estado, previa["fecha_programada"], fase,
                                   previa["con_id"], previa["id_sesion_plan"], repetida=previa.get("repetida", False))
            del resultado["duplicada"]
            resultado.update(nombre=contenido["nombre"] if contenido else None, detalleDisponible=contenido is not None)
            salida.append(resultado)
        return {"pendientes": salida}

    def _anotar(self, clave, intento, estado, fase, identificador, fecha, id_plan, conocido=None):
        """Guarda el resultado. Si la base falla, se informa sin repetir ninguna escritura en Garmin."""
        aviso = None
        try:
            if not self.repo.marcar_publicacion(clave, intento, estado, identificador, fase=fase):
                aviso = SIN_CONFIRMACION
        except Exception as e:  # noqa: BLE001 — solo el tipo: el detalle puede llevar datos
            log.warning("No se ha podido guardar el resultado de la publicación (%s)", type(e).__name__)
            aviso = SIN_CONFIRMACION
        return _resultado(clave, estado, fecha, fase, identificador or conocido, id_plan, aviso)

    def _programar(self, api, identificador, fecha):
        try:
            self.garmin.programar(api, identificador, fecha)
        except g.Rechazado:
            return "creado_sin_programar", "creada"
        except Exception as e:  # noqa: BLE001 — solo el tipo: el detalle puede llevar datos
            log.warning("Programación en Garmin sin resultado conocido (%s)", type(e).__name__)
            return "creado_sin_programar", "programando"
        return "programado", "resuelta"

    def _enviar(self, clave, intento, contenido, fecha):
        """(estado, fase, identificador). Cada llamada a Garmin va detrás de su fase guardada."""
        try:
            api = self.garmin.conectar()
        except g.SinSesion:
            return "fallido", "resuelta", None
        if not self.repo.marcar_fase(clave, intento, "creando", "reservada"):
            raise Conflicto("La publicación ya no está en curso. No se ha enviado nada.")
        try:
            identificador = self.garmin.subir(api, contenido["nombre"], contenido["pasos"])
        except g.Rechazado:
            return "fallido", "resuelta", None
        except Exception as e:  # noqa: BLE001 — solo el tipo: el detalle puede llevar datos
            log.warning("Subida a Garmin sin resultado conocido (%s)", type(e).__name__)
            return "resultado_desconocido", "creando", None
        if not identificador:
            return "resultado_desconocido", "creando", None
        try:
            guardado = (self.repo.guardar_identificador(clave, intento, identificador)
                        and self.repo.marcar_fase(clave, intento, "programando", "creada"))
        except Exception as e:  # noqa: BLE001
            log.warning("No se ha podido guardar la creación (%s)", type(e).__name__)
            guardado = False
        if not guardado:  # sin la fase guardada no se programa
            return "creado_sin_programar", "creada", identificador
        estado, fase = self._programar(api, identificador, fecha)
        return estado, fase, identificador
