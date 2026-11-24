"""Arnés de prueba de los scripts de entrenamientos (specs 0012 y 0020). NO toca Garmin.

Ejecuta un script de esta carpeta con --ejecutar, pero:
  1. bloquea la red (cualquier conexión lanza un error), y
  2. sustituye garminconnect.Garmin por una clase falsa que solo anota las llamadas.
Imprime un JSON con la huella SHA-256 de las llamadas (borrados, entrenamientos subidos, fechas y envíos),
cuántas hubo y cómo terminó. No imprime el contenido de los entrenamientos.

Uso (lo lanza `comprobar.py entrenamientos`):  python scripts/entrenamientos/arnes.py <script.py>
"""
import hashlib
import io
import json
import runpy
import socket
import sys
from contextlib import redirect_stdout
from pathlib import Path


def _sin_red(*a, **k):
    raise RuntimeError("red bloqueada por el arnés")


# 1) Red bloqueada antes de importar nada que pueda conectarse
socket.socket.connect = _sin_red
socket.socket.connect_ex = _sin_red
socket.create_connection = _sin_red
socket.getaddrinfo = _sin_red

# 2) Garmin falso
import garminconnect  # noqa: E402

LLAMADAS = []


class GarminFalso:
    _n = 1000

    def __init__(self, *a, **k): LLAMADAS.append(["init"])
    def login(self, ruta=None): LLAMADAS.append(["login", Path(ruta).name if ruta else None])
    def delete_workout(self, wid): LLAMADAS.append(["delete", wid])

    def upload_running_workout(self, w):
        GarminFalso._n += 1
        LLAMADAS.append(["upload", w.to_dict()])
        return {"workoutId": GarminFalso._n}

    def schedule_workout(self, wid, fecha): LLAMADAS.append(["schedule", wid, fecha]); return {}
    def push_workout_to_device(self, wid): LLAMADAS.append(["push", wid]); return [{"deviceName": "FALSO"}]


garminconnect.Garmin = GarminFalso

if __name__ == "__main__":
    script = Path(sys.argv[1]).resolve()
    sys.argv = [str(script), "--ejecutar"]
    sys.path.insert(0, str(script.parent))
    salida = "ok"
    with redirect_stdout(io.StringIO()):  # los mensajes del script no interesan aquí
        try:
            runpy.run_path(str(script), run_name="__main__")
        except SystemExit as e:
            salida = f"salió con {e.code}"
        except Exception as e:  # noqa: BLE001
            salida = f"error: {type(e).__name__}: {e}"
    datos = json.dumps(LLAMADAS, sort_keys=True, ensure_ascii=False, default=str)
    print(json.dumps({"huella": hashlib.sha256(datos.encode()).hexdigest()[:16], "llamadas": len(LLAMADAS), "salida": salida}))
