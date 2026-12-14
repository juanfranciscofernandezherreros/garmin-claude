"""El botón «Sincronizar» de PLAN (spec 0100): lo que hay en el calendario de Garmin pasa a la base.

Solo lee Garmin. Si la lectura falla, la base no se toca.
"""
import logging
import threading
from datetime import date, timedelta

from app.domain.errors import Conflicto, ErrorSincronizacion
from app.integrations import garmin_plan as gp

log = logging.getLogger(__name__)

DIAS = 364  # desde hoy: más allá de la carrera
SIN_LEER = "No se ha podido leer el calendario de Garmin. No se ha cambiado nada; vuelve a intentarlo."


class SincronizadorPlan:
    def __init__(self, repo, garmin=None, hoy=date.today):
        self.repo, self.garmin, self.hoy = repo, garmin or gp.Garmin(), hoy
        self._cerrojo = threading.Lock()

    def sincronizar(self):
        if not self._cerrojo.acquire(blocking=False):
            raise Conflicto("Ya hay una sincronización en marcha.")
        try:
            desde = self.hoy()
            hasta = desde + timedelta(days=DIAS)
            try:
                entradas, descartadas, sesiones = self._leer(desde, hasta)
            except Exception as e:  # noqa: BLE001 — solo el tipo: el detalle puede llevar datos
                log.warning("No se ha podido leer el calendario de Garmin (%s)", type(e).__name__)
                raise ErrorSincronizacion(SIN_LEER) from None
            # Con entradas sin fecha legible no se sabe si algo falta: no se borra
            cuenta = self.repo.reflejar(str(desde), str(hasta), sesiones, borrar=not descartadas)
            return {"sesiones": len(sesiones), **cuenta, "sinGuardar": entradas + descartadas - len(sesiones)}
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
            identificador = gp.identidad_garmin(entrada.get("workoutId"))
            if not identificador:
                continue  # sin entrenamiento detrás no hay nada que guardar
            if identificador not in detalles:
                try:
                    detalles[identificador] = self.garmin.entrenamiento(api, entrada["workoutId"])
                except Exception as e:  # noqa: BLE001 — sin detalle se guarda sin pasos
                    log.warning("No se ha podido leer un entrenamiento de Garmin (%s)", type(e).__name__)
                    detalles[identificador] = None
                self.garmin.pausa(gp.PAUSA)
            sesiones.append(gp.sesion_de(entrada, detalles[identificador]))
        return len(entradas), descartadas, sesiones
