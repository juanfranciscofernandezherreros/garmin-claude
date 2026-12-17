"""Sincronizar con Garmin en producción (spec 0103, D5, T057): la misma política fija que el PC, en el mismo proceso.

En la Lambda no hay procesos aparte ni `.garmin_tokens`: la sesión con Garmin se abre con el usuario y la contraseña
que el puente de Amplify pasa solo en `POST /api/v1/sync` (variables secretas de producción que pone el propietario).
Las credenciales viven en una variable de contexto mientras dura la petición; nunca se registran, no se escriben en
ficheros ni en la base, y los tokens que da Garmin se quedan en memoria. Sin argumentos de la petición, sin borrar
actividades y sin reintentos: si Garmin pide verificación o limita el acceso, se avisa con un mensaje fijo y la nube
no vuelve a intentarlo hasta pasado FRENO.
"""
import contextlib
import contextvars
import io
import logging
from datetime import datetime, timedelta, timezone

from app.domain.errors import Conflicto, ErrorSincronizacion
from app.domain.identidad import exigir_propietario
from app.integrations import garmin_client
from app.repositories import garmin_data
from app.services import sync_service

log = logging.getLogger("sync")

CREDENCIALES = contextvars.ContextVar("credenciales_garmin", default=None)
FRENO = timedelta(minutes=30)
MARCA_FRENO = "_freno_sync_nube"  # en garmin.metricas; los nombres con «_» no van al dashboard

FALTAN = "Faltan las credenciales de Garmin en producción."
VERIFICACION = ("Garmin pide verificación: entra una vez en la web de Garmin o sincroniza desde el PC y vuelve a "
                "intentarlo más tarde.")
ACCESO = "Garmin no acepta el usuario o la contraseña de producción."
LIMITADO = "Garmin ha limitado el acceso. Espera antes de volver a intentarlo."
FRENADO = "Garmin rechazó el último intento: la nube espera 30 minutos antes de volver a probar."
INCOMPLETA = "Garmin no ha dado la lista de actividades; lo demás se ha guardado. Vuelve a intentarlo en unos minutos."
SIN_BASE = "No se puede guardar en la base: comprueba la conexión y vuelve a intentarlo."
OTRO = "Garmin no ha respondido bien. Vuelve a intentarlo en unos minutos."


class Frenar(Exception):
    """Fallo de Garmin tras el que no se debe reintentar enseguida. Lleva el mensaje fijo."""


def _ahora():
    return datetime.now(timezone.utc)


def frenado(bd, ahora=None):
    filas = bd.run("SELECT datos->>'hasta' FROM garmin.metricas WHERE user_id = :u AND nombre = :n",
                   u=bd.usuario, n=MARCA_FRENO)
    if not filas or not filas[0][0]:
        return False
    try:
        return datetime.fromisoformat(filas[0][0]) > (ahora or _ahora())
    except ValueError:
        return False


def frenar(bd, ahora=None):
    bd.guardar_metrica(MARCA_FRENO, {"hasta": ((ahora or _ahora()) + FRENO).isoformat()})


def abrir_sesion(conectar):
    """El cliente de Garmin con las credenciales de la petición, o Frenar/ErrorSincronizacion con un mensaje fijo."""
    credenciales = CREDENCIALES.get()
    if not credenciales:
        raise ErrorSincronizacion(FALTAN)
    from garminconnect import GarminConnectAuthenticationError, GarminConnectTooManyRequestsError
    try:
        api, mfa = conectar(*credenciales)
    except GarminConnectTooManyRequestsError:
        raise Frenar(LIMITADO) from None
    except GarminConnectAuthenticationError as e:
        # El texto de la librería no se enseña: puede nombrar la cuenta
        raise Frenar(ACCESO) from None
    except Exception as e:  # noqa: BLE001
        log.warning("Login de Garmin en la nube: %s", type(e).__name__)
        raise Frenar(OTRO) from None
    if mfa:
        raise Frenar(VERIFICACION)
    return api


class SincronizadorNube:
    """El mismo resultado que Sincronizador del PC ({estado, resumen}), sin procesos aparte."""

    def __init__(self, base=garmin_data.BD, conectar=garmin_client.conectar_con_clave, ahora=_ahora):
        self.base, self.conectar, self.ahora = base, conectar, ahora

    def __call__(self):
        exigir_propietario()  # spec 0106: las credenciales de Garmin son solo de la cuenta propietaria
        try:
            bd = self.base()
        except garmin_data.ErrorBD:
            raise ErrorSincronizacion(SIN_BASE) from None
        try:
            if not bd.candado_sync():
                raise Conflicto("Ya se está sincronizando.")
            if frenado(bd, self.ahora()):
                raise ErrorSincronizacion(FRENADO)
            try:
                api = abrir_sesion(self.conectar)
            except Frenar as e:
                frenar(bd, self.ahora())
                raise ErrorSincronizacion(str(e)) from None
            salida = io.StringIO()
            with contextlib.redirect_stdout(salida):
                sync_service.sincronizar(bd, api)  # política fija: sin fechas ni borrados
                sync_service.completar_detalles(bd, lambda: api)
            resumen = next((l.strip() for l in salida.getvalue().splitlines() if l.startswith("Sync OK")), None)
            return {"estado": "ok", "resumen": resumen or "Sincronización terminada."}
        except sync_service.SincronizacionIncompleta:
            raise ErrorSincronizacion(INCOMPLETA) from None
        except garmin_data.ErrorBD:
            raise ErrorSincronizacion(SIN_BASE) from None
        except (ErrorSincronizacion, Conflicto):
            raise
        except Exception as e:  # noqa: BLE001 — solo el tipo: el texto puede llevar datos
            log.warning("Sincronización en la nube: %s", type(e).__name__)
            raise ErrorSincronizacion(OTRO) from None
        finally:
            bd.cerrar()  # suelta también el candado
