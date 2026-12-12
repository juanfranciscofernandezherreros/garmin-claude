"""La web con las respuestas guardadas (spec 0096, T020): reutiliza las piezas de frontend/tests/lib/servidor_fixtures.py.

  python -m backend.tests.performance.auditoria.fixtures_web PUERTO

Como aquel (PUERTO la página, PUERTO+1 la API de fixtures, PUERTO+2 la API sin base), más /sin-datos/ (base vacía,
PUERTO+3 hace de API) y /sin-api/ (apunta a un puerto sin nadie, el 9), y sin buscar navegador:
su `main` llama a una función que ya no existe (hallazgo anotado en la spec; no se corrige aquí).
"""
import json
import shutil
import sys
import tempfile
from functools import partial
from pathlib import Path

from frontend import montaje
from frontend.tests.lib import servidor_fixtures as s

from . import aislamiento


def main(base):
    aislamiento.vigilar()
    carpeta = Path(tempfile.mkdtemp(prefix="garmin-claude-fix-"))
    try:
        montaje.construir_dist(carpeta, origen_api=f"http://127.0.0.1:{base + 1}")
        montaje.construir_dist(carpeta / "base-caida", origen_api=f"http://127.0.0.1:{base + 2}")
        montaje.construir_dist(carpeta / "sin-datos", origen_api=f"http://127.0.0.1:{base + 3}")
        montaje.construir_dist(carpeta / "sin-api", origen_api="http://127.0.0.1:9")
        origen = f"http://127.0.0.1:{base}"
        vacia = s.leer("errores.json")["casos"]["sin_datos"]
        s.servir(base + 3, partial(s.Api, origen=origen, respuestas=lambda _: vacia))
        s.servir(base, partial(s.Callado, directory=str(carpeta)))
        s.servir(base + 1, partial(s.Api, origen=origen, respuestas=s.completas()))
        s.servir(base + 2, partial(s.Api, origen=origen, respuestas=s.sin_base()))
        print(json.dumps({"listo": True}), flush=True)
        sys.stdin.read()
    finally:
        shutil.rmtree(carpeta, ignore_errors=True)


if __name__ == "__main__":
    main(int(sys.argv[1]))
