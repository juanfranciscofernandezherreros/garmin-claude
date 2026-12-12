"""Un proceso de la aplicación, vigilado (spec 0096): la API o el servidor de la web.

  python -m backend.tests.performance.auditoria.hijo api PUERTO
  python -m backend.tests.performance.auditoria.hijo web PUERTO CARPETA

Solo lo lanza `servicios.py`, con el entorno de la instancia desechable. La primera línea que escribe es su pid.
"""
import json
import os
import sys
from functools import partial

from . import aislamiento


def main(argumentos):
    que, puerto = argumentos[0], int(argumentos[1])
    aislamiento.vigilar()
    print(json.dumps({"pid": os.getpid()}), flush=True)
    if que == "api":
        import uvicorn
        uvicorn.run("app.main:app", host=aislamiento.LOCAL, port=puerto, log_level="warning", access_log=False)
    elif que == "web":
        from frontend import serve

        class Callado(serve.NoCache):
            def log_message(self, *_):
                pass

        serve.Servidor((aislamiento.LOCAL, puerto), partial(Callado, directory=argumentos[2])).serve_forever()
    else:
        raise SystemExit("api o web")


if __name__ == "__main__":
    main(sys.argv[1:])
