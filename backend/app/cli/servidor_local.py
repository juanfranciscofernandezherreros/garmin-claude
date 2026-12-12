"""Abre el dashboard en este ordenador: la API (127.0.0.1:5182) y el frontend (127.0.0.1:5180).

Uso: python backend\\app\\cli\\servidor_local.py [--abrir]

Solo arranca y cierra procesos: no lee la base ni atiende peticiones. La API es app.main; la página la monta
frontend/montaje.py en frontend/dist/ y la sirve frontend/serve.py. Al cerrar esta ventana se cierran los dos.
"""
import argparse
import os
import socket
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

if __package__ in (None, ""):  # ejecutado como fichero: backend/ en la ruta
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.config.settings import HOST, PUERTO_API, PUERTO_FRONTEND, RAIZ

FRONTEND = RAIZ / "frontend"
DIRECCION = f"http://{HOST}:{PUERTO_FRONTEND}/"


def orden_api():
    """La API, solo en 127.0.0.1 y sin registro de direcciones."""
    return [sys.executable, "-m", "uvicorn", "app.main:app", "--app-dir", str(RAIZ / "backend"), "--host", HOST,
            "--port", str(PUERTO_API), "--log-level", "warning", "--no-access-log"]


def orden_web():
    return [sys.executable, str(FRONTEND / "serve.py"), str(PUERTO_FRONTEND), str(FRONTEND / "dist")]


def montar():
    """Deja frontend/dist/ al día. Devuelve si ha podido."""
    entorno = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    return subprocess.run([sys.executable, str(FRONTEND / "montaje.py"), "dist"], cwd=RAIZ, env=entorno,
                          stdout=subprocess.DEVNULL).returncode == 0


def _ocupado(puerto):
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex((HOST, puerto)) == 0


def esperar_listo(procesos, ocupado=_ocupado, limite=60, dormir=time.sleep, reloj=time.monotonic):
    """Espera a que escuchen los dos puertos (spec 0096, P21). False si un proceso propio se cierra o pasa el límite.

    Solo mira los procesos que se han lanzado aquí y los puertos de siempre: no cierra ni toca nada ajeno.
    """
    hasta = reloj() + limite
    while reloj() < hasta:
        if any(p.poll() is not None for p in procesos):
            return False
        if all(ocupado(p) for p in (PUERTO_FRONTEND, PUERTO_API)):
            return True
        dormir(0.1)
    return False


def abrir(en_navegador, lanzar=subprocess.Popen, ocupado=_ocupado, preparar=montar, navegador=webbrowser.open,
          esperar=esperar_listo):
    """Arranca los dos y espera; al terminar los cierra. Las pruebas cambian las piezas."""
    ocupados = [p for p in (PUERTO_FRONTEND, PUERTO_API) if ocupado(p)]
    if len(ocupados) == 2:
        if en_navegador:
            navegador(DIRECCION)
        print(f"El dashboard ya está abierto en {DIRECCION}")
        return 0
    if ocupados:
        print(f"El puerto {ocupados[0]} ya está en uso: cierra el dashboard que esté abierto y vuelve a intentarlo.")
        return 1
    if not preparar():
        print("No se ha podido preparar la página del dashboard.")
        return 1
    procesos = []
    try:
        procesos.append(lanzar(orden_web(), cwd=RAIZ, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        procesos.append(lanzar(orden_api(), cwd=RAIZ))
        print(f"Dashboard en {DIRECCION}  (deja esta ventana abierta; ciérrala para terminar)", flush=True)
        listo = esperar(procesos, ocupado)
        if not listo and any(p.poll() is not None for p in procesos):
            print("Un proceso del dashboard se ha cerrado al arrancar.")
            return 1
        if en_navegador:
            navegador(DIRECCION)  # con los puertos ya abiertos; si tarda más de lo normal, se abre igualmente
        codigo = procesos[-1].wait()
        print("La API se ha cerrado.")
        return codigo
    except KeyboardInterrupt:
        return 0
    finally:
        for proceso in procesos:
            if proceso.poll() is None:
                proceso.terminate()
                proceso.wait()


def main():
    ap = argparse.ArgumentParser(description="Abre el dashboard en este ordenador.")
    ap.add_argument("--abrir", action="store_true", help="abrir el dashboard en el navegador")
    return abrir(ap.parse_args().abrir)


if __name__ == "__main__":
    sys.exit(main())
