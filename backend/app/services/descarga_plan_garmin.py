"""Descargar el calendario de Garmin (spec 0100): solo lee Garmin y guarda una copia local.

Repetir la descarga no duplica (cada sesión tiene una identidad estable). Si falla la lectura no se toca la copia
anterior y queda apuntado que no está al día.
"""
import logging
import threading

from app.domain.calculations.comparacion_plan import presentar_sesion
from app.domain.errors import Conflicto, ErrorSincronizacion
from app.integrations import garmin_plan as gp

log = logging.getLogger(__name__)

SIN_LEER = ("No se ha podido leer el calendario de Garmin. Se conserva la última copia; comprueba la conexión y vuelve "
            "a intentarlo.")


class Descargador:
    def __init__(self, repo, garmin=None):
        self.repo, self.garmin = repo, garmin or gp.Garmin()
        self._cerrojo = threading.Lock()

    def descargar(self, desde, hasta):
        """desde, hasta: date."""
        if not self._cerrojo.acquire(blocking=False):
            raise Conflicto("Ya hay una descarga en marcha.")
        try:
            try:
                sesiones, descartadas = self._leer(desde, hasta)
            except Exception as e:  # noqa: BLE001 — solo el tipo: el detalle puede llevar datos
                log.warning("No se ha podido leer el calendario de Garmin (%s)", type(e).__name__)
                self.repo.anotar_fallo(str(desde), str(hasta))
                raise ErrorSincronizacion(SIN_LEER) from None
            descarga = self.repo.guardar_descarga(str(desde), str(hasta), sesiones)
            copia = [s for s in self.repo.copia(str(desde), str(hasta)) if s["presente"]]
            return {"descarga": descarga, "sesiones": [presentar_sesion(s) for s in copia], "descartadas": descartadas}
        finally:
            self._cerrojo.release()

    def _leer(self, desde, hasta):
        api = self.garmin.conectar()
        items = []
        for anio, mes in gp.meses(desde, hasta):
            items += self.garmin.calendario(api, anio, mes)
            self.garmin.pausa(gp.PAUSA)
        entradas, descartadas = gp.entradas(items, desde, hasta)
        detalles, sesiones = {}, []
        for entrada in entradas:
            identificador = entrada.get("workoutId")
            if identificador and identificador not in detalles:
                try:
                    detalles[identificador] = self.garmin.entrenamiento(api, identificador)
                except Exception as e:  # noqa: BLE001 — sin detalle se guarda como incompleta
                    log.warning("No se ha podido leer un entrenamiento de Garmin (%s)", type(e).__name__)
                    detalles[identificador] = None
                self.garmin.pausa(gp.PAUSA)
            sesiones.append(gp.sesion_de(entrada, detalles.get(identificador)))
        return gp.con_identidad(sesiones), descartadas
