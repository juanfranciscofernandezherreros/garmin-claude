"""Sincroniza sin ventana ni pausas (specs 0095 y 0108; sustituye a run_sync.bat): garmin_sync.py y garmin_details.py.

Puede programarse: nunca espera una tecla. La salida de consola va a sync_output.log, no a sync.log (lo escriben los
propios programas con logging; compartirlo daría PermissionError). Nunca --borrar-eliminadas."""
import sys

import lanzador

if __name__ == "__main__":
    lanzador.asegurar_venv(__file__)
    with open(lanzador.RAIZ / "sync_output.log", "a", encoding="utf-8") as registro:
        codigos = [lanzador.ejecutar(orden, salida=registro) for orden in ("garmin_sync", "garmin_details")]
    sys.exit(max(codigos))
