"""Servidor local de ficheros sin caché: siempre muestra lo recién generado. Solo en 127.0.0.1.
Uso: python frontend/serve.py [puerto] [carpeta]

También sirve el frontend conectado (spec 0089): backend/app/cli/servidor_local.py lo lanza sobre frontend/dist/.
"""
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


class NoCache(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, must-revalidate")
        super().end_headers()


class Servidor(ThreadingHTTPServer):
    allow_reuse_address = False  # en Windows, True dejaría abrir dos programas en el mismo puerto


def crear(puerto, carpeta="."):
    return Servidor(("127.0.0.1", puerto), partial(NoCache, directory=str(carpeta)))


if __name__ == "__main__":
    # 5180 queda fuera de los puertos que reserva Windows (8765–8864 tras un reinicio)
    crear(int(sys.argv[1]) if len(sys.argv) > 1 else 5180, sys.argv[2] if len(sys.argv) > 2 else ".").serve_forever()
