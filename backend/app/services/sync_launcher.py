"""Sincronizar desde la API (spec 0089, T028; spec 0058): una sola a la vez, con límite de tiempo y devolviendo solo
recuentos. Nunca borra actividades ni escribe en Garmin."""
import subprocess
import threading
import time

from app.domain.errors import Conflicto, ErrorSincronizacion
from app.integrations import sync_runner

LIMITE = 600  # segundos para los dos programas juntos
TARDA = "La sincronización ha tardado más de 10 minutos y se ha cortado. Vuelve a intentarlo."


def motivo(errores):
    """Mensaje fijo para un fallo: la salida de error no se envía (puede llevar detalles de la conexión)."""
    e = errores.lower()
    if "ya se está sincronizando" in e:
        return "Ya se está sincronizando (en la nube o en otra ventana). Vuelve a intentarlo en unos minutos."
    if "lista de actividades" in e:
        return "Garmin no ha dado la lista de actividades; lo demás se ha guardado. Vuelve a intentarlo en unos minutos."
    if "no hay tokens" in e:
        return "No hay sesión de Garmin: ejecuta backend\\app\\cli\\garmin_login.py en la terminal y vuelve a intentarlo."
    if any(x in e for x in ("401", "403", "unauthorized", "authentication", "oauth", "token")):
        return "La sesión de Garmin ha caducado: ejecuta backend\\app\\cli\\garmin_login.py en la terminal y vuelve a intentarlo."
    if any(x in e for x in ("la base", "conectar con")):
        return "No se puede guardar en la base: comprueba la conexión y vuelve a intentarlo."
    return "Garmin no ha respondido bien. Vuelve a intentarlo en unos minutos."


class Sincronizador:
    def __init__(self, ejecutar=sync_runner.ejecutar, limite=LIMITE):
        self.ejecutar, self.limite = ejecutar, limite
        self._en_marcha = threading.Lock()

    def __call__(self):
        if not self._en_marcha.acquire(blocking=False):
            raise Conflicto("Ya se está sincronizando.")
        try:
            inicio, resumen = time.monotonic(), None
            for script in sync_runner.SCRIPTS:
                quedan = self.limite - (time.monotonic() - inicio)
                if quedan <= 0:
                    raise ErrorSincronizacion(TARDA)
                try:
                    codigo, salida, errores = self.ejecutar(script, quedan)
                except subprocess.TimeoutExpired:
                    raise ErrorSincronizacion(TARDA) from None
                if codigo:
                    raise ErrorSincronizacion(motivo(errores))
                if resumen is None:
                    # La línea «Sync OK (...)» solo lleva recuentos: días, actividades y huecos
                    resumen = next((l.strip() for l in salida.splitlines() if l.startswith("Sync OK")), None)
            return {"estado": "ok", "resumen": resumen or "Sincronización terminada."}
        finally:
            self._en_marcha.release()
