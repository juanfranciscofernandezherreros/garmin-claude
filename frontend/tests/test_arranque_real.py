"""Spec 0093 (T053): el programa local con procesos de verdad, en puertos libres. Sin base ni Garmin: solo se piden la
documentación de la API y la página, que no leen datos.
"""
import contextlib
import io
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))
from app.cli import servidor_local  # noqa: E402


def libre():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def pedir(url, **cabeceras):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=cabeceras), timeout=5) as r:
            return r.status
    except urllib.error.HTTPError as e:
        e.close()
        return e.code


@unittest.skipUnless(__import__("importlib").util.find_spec("uvicorn"), "falta uvicorn")
class ArranqueRealTest(unittest.TestCase):
    def test_arranca_atiende_y_al_cerrar_no_deja_procesos(self):
        web, api = libre(), libre()
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        (Path(temporal.name) / "index.html").write_text("<title>prueba</title>", encoding="utf-8")
        procesos = []

        def lanzar(orden, **opciones):
            procesos.append(subprocess.Popen(orden, **{**opciones, "stdout": subprocess.DEVNULL,
                                                       "stderr": subprocess.DEVNULL}))
            return procesos[-1]

        def orden_web():
            return [sys.executable, str(servidor_local.FRONTEND / "serve.py"), str(web), temporal.name]

        with mock.patch.multiple(servidor_local, PUERTO_API=api, PUERTO_FRONTEND=web, orden_web=orden_web):
            with contextlib.redirect_stdout(io.StringIO()):
                hilo = threading.Thread(target=servidor_local.abrir, daemon=True,
                                        kwargs={"en_navegador": False, "lanzar": lanzar, "preparar": lambda: True})
                hilo.start()
                try:
                    for _ in range(200):
                        if servidor_local._ocupado(api) and servidor_local._ocupado(web):
                            break
                        time.sleep(0.1)
                    base = f"http://127.0.0.1:{api}/api/v1"
                    self.assertEqual(pedir(f"http://127.0.0.1:{web}/"), 200)
                    self.assertEqual(pedir(f"{base}/docs"), 200)
                    self.assertEqual(pedir(f"{base}/openapi.json", **{"X-Notas": "1"}), 200)
                    self.assertEqual(pedir(f"{base}/notas"), 403)  # sin X-Notas
                    self.assertEqual(pedir(f"{base}/notas", **{"X-Notas": "1", "Origin": "http://ejemplo.com"}), 403)
                    self.assertEqual(pedir(f"{base}/notas", **{"X-Notas": "1", "Host": "ejemplo.com"}), 403)
                    # Si no ha podido liberar los puertos, no arranca ni mata procesos ajenos (spec 0101).
                    self.assertEqual(servidor_local.abrir(False, lanzar=lanzar, liberar=lambda: None,
                                                            dormir=lambda _: None), 1)
                    self.assertEqual(len(procesos), 2)
                finally:
                    if len(procesos) > 1:
                        procesos[1].terminate()  # como cerrar la ventana de la API
                    hilo.join(20)
        self.assertFalse(hilo.is_alive())
        self.assertTrue(all(p.poll() is not None for p in procesos), "ha quedado un proceso vivo")
        self.assertFalse(servidor_local._ocupado(web))


if __name__ == "__main__":
    unittest.main()
