"""Dobles de la spec 0100: el repositorio en memoria y Garmin. Sin red ni base."""
from unittest import mock

from app.integrations import garmin_entrenamientos as g
from app.integrations import garmin_plan as gp


class ClientePlanFalso:
    """El cliente de garminconnect: calendario y entrenamientos inventados, solo lectura. `fallos`: {método: excepción}."""

    def __init__(self, calendario=(), entrenamientos=None, **fallos):
        self.calendario, self.entrenamientos, self.fallos = list(calendario), dict(entrenamientos or {}), fallos

    def _fallo(self, metodo):
        if metodo in self.fallos:
            raise self.fallos[metodo]

    def get_scheduled_workouts(self, anio, mes):
        self._fallo("get_scheduled_workouts")
        prefijo = f"{anio:04d}-{mes:02d}"
        return {"calendarItems": [e for e in self.calendario if str(e["date"]).startswith(prefijo)]}

    def get_workout_by_id(self, identificador):
        self._fallo("get_workout_by_id")
        return self.entrenamientos[str(identificador)]


class GarminPlanFalso(gp.Garmin):
    """El adaptador real con el cliente simulado y sin pausas."""

    pausa = staticmethod(lambda segundos: None)

    def __init__(self, sin_sesion=False, **cliente):
        self.cliente, self.sin_sesion, self.conexiones = ClientePlanFalso(**cliente), sin_sesion, 0

    def conectar(self):
        self.conexiones += 1
        if self.sin_sesion:
            raise g.SinSesion
        return self.cliente


class RepoPlanMemoria:
    """El contrato de app/repositories/plan_garmin."""

    def __init__(self):
        self.llamadas = []

    def reflejar(self, desde, hasta, sesiones, borrar=True):
        self.llamadas.append((desde, hasta, sesiones, borrar))
        return {"creadas": len(sesiones), "actualizadas": 0, "borradas": 0}


def sin_red(prueba):
    """Cualquier conexión de verdad hace fallar la prueba."""
    for objetivo in ("socket.socket.connect", "socket.create_connection"):
        red = mock.patch(objetivo, side_effect=AssertionError("llamada de red en una prueba"))
        red.start()
        prueba.addCleanup(red.stop)
