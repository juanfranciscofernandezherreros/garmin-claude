"""Servidor local del dashboard sin caché: siempre muestra el dashboard.html recién generado.
Uso: python serve.py [puerto] [carpeta]"""
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


class NoCache(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, must-revalidate")
        super().end_headers()


port = int(sys.argv[1]) if len(sys.argv) > 1 else 5180  # fuera de los puertos que reserva Windows (8765–8864 tras un reinicio)
folder = sys.argv[2] if len(sys.argv) > 2 else "."
ThreadingHTTPServer(("127.0.0.1", port), partial(NoCache, directory=folder)).serve_forever()
