"""La web conectada con los fixtures de la spec 0093 (T004 y T005). DATOS INVENTADOS: sin base, sin Garmin y sin .env.

  python frontend/tests/lib/servidor_fixtures.py PUERTO [react]   («react»: la web nueva en vez de la anterior)

Solo en 127.0.0.1: PUERTO sirve la página (y en /base-caida/ la misma apuntando a una API sin base), PUERTO+1 contesta
como la API con los fixtures «completo» y PUERTO+2 con el error «base no disponible». Solo lecturas: no guarda nada.
Escribe una línea JSON cuando está listo y se cierra al cerrarse su entrada.
"""
import json
import shutil
import sys
import tempfile
import threading
from functools import partial
from http.server import BaseHTTPRequestHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True

import comprobar  # noqa: E402
from frontend import ensamblar, montaje, serve  # noqa: E402

FIXTURES = ROOT / "frontend" / "tests" / "fixtures"


def leer(ruta):
    return json.loads((FIXTURES / ruta).read_text(encoding="utf-8"))


class Api(BaseHTTPRequestHandler):
    """GET de /api/v1/ con lo guardado; el dashboard contesta 304 si la página ya tiene la marca."""

    def __init__(self, *args, origen, respuestas, **kwargs):
        self.origen, self.respuestas = origen, respuestas
        super().__init__(*args, **kwargs)

    def log_message(self, *_):
        pass

    def _responder(self, estado, cuerpo=None, **cabeceras):
        datos = b"" if cuerpo is None else json.dumps(cuerpo, ensure_ascii=False).encode("utf-8")
        self.send_response(estado)
        for k, v in {"Access-Control-Allow-Origin": self.origen, "Access-Control-Expose-Headers": "ETag",
                     "Cache-Control": "no-store", "Content-Type": "application/json",
                     "Content-Length": str(len(datos)), **cabeceras}.items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(datos)

    def do_OPTIONS(self):
        self._responder(204, **{"Access-Control-Allow-Headers": "x-notas, content-type, if-none-match",
                                "Access-Control-Allow-Methods": "GET"})

    def do_GET(self):
        nombre = self.path.removeprefix("/api/v1/").partition("?")[0]
        caso = self.respuestas(nombre)
        if caso is None:
            return self._responder(404, {"code": "peticion", "message": "No existe.", "request_id": None,
                                         "field_errors": None})
        marca = '"fixtures"'
        if nombre == "dashboard" and "fresco=true" not in self.path and self.headers.get("If-None-Match") == marca:
            return self._responder(304, ETag=marca)
        extra = {"ETag": marca} if nombre in ("dashboard", "vistas") and caso["estado"] == 200 else {}
        self._responder(caso["estado"], caso["cuerpo"], **extra)


def completas():
    nombres = ("health", "dashboard", "vistas", "notas", "comidas", "peso", "bascula", "plan", "comparacion")
    casos = {n: leer(f"completo/{n}.json") for n in nombres}
    return casos.get


def sin_base():
    caso = leer("errores.json")["casos"]["base_no_disponible"]
    return lambda nombre: caso


class Callado(serve.NoCache):
    def log_message(self, *_):
        pass


def servir(puerto, manejador):
    servidor = serve.Servidor(("127.0.0.1", puerto), manejador)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()


def main(base, react=False):
    carpeta = Path(tempfile.mkdtemp(prefix="garmin-claude-fix-"))
    try:
        construir = montaje.construir_dist if react else ensamblar.construir_dist
        construir(carpeta, origen_api=f"http://127.0.0.1:{base + 1}")
        construir(carpeta / "base-caida", origen_api=f"http://127.0.0.1:{base + 2}")
        origen = f"http://127.0.0.1:{base}"
        servir(base, partial(Callado, directory=str(carpeta)))
        servir(base + 1, partial(Api, origen=origen, respuestas=completas()))
        servir(base + 2, partial(Api, origen=origen, respuestas=sin_base()))
        print(json.dumps({"listo": True, "navegador": comprobar._buscar_navegador(), "dist": str(carpeta)}),
              flush=True)
        sys.stdin.read()
    finally:
        shutil.rmtree(carpeta, ignore_errors=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2:] == ["react"])
