"""Abre el dashboard en este ordenador: la API (127.0.0.1:5182) y el frontend (127.0.0.1:5180).

Uso: python backend\\app\\cli\\servidor_local.py [--abrir]

Solo arranca y cierra procesos: no lee la base ni atiende peticiones. La API es app.main; la página la monta
frontend/montaje.py en frontend/dist/ y la sirve frontend/serve.py. Al cerrar esta ventana se cierran los dos.
"""
import argparse
import json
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


def sobrantes(procesos, yo):
    """Los procesos de un dashboard de este proyecto que siguen abiertos, sin contar este ni quienes lo han lanzado."""
    padres = {p["ProcessId"]: p["ParentProcessId"] for p in procesos}
    mios = {yo}
    while padres.get(yo) and padres[yo] not in mios:
        yo = padres[yo]
        mios.add(yo)
    web, api = str(FRONTEND / "serve.py").lower(), str(RAIZ / "backend").lower()

    def es_del_dashboard(nombre, orden):
        # Spec 0108: el lanzador es abrir_dashboard.py (antes, «Abrir dashboard.bat» en un cmd.exe)
        return nombre == "python.exe" and ("abrir_dashboard.py" in orden or "servidor_local.py" in orden or web in orden
                                           or ("app.main:app" in orden and api in orden))

    return [p["ProcessId"] for p in procesos if p["ProcessId"] not in mios
            and es_del_dashboard((p["Name"] or "").lower(), (p["CommandLine"] or "").lower())]


def liberar_puertos():
    """Cierra el dashboard que ya esté abierto (también la API que se haya quedado sola). Lo ajeno no se toca."""
    consulta = ("[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-CimInstance Win32_Process | "
                "Select-Object ProcessId,ParentProcessId,Name,CommandLine | ConvertTo-Json -Compress")
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-Command", consulta], capture_output=True, encoding="utf-8",
                           timeout=60)
        for pid in sobrantes(json.loads(r.stdout), os.getpid()):
            subprocess.run(["taskkill", "/F", "/PID", str(pid)], capture_output=True)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        print("No se han podido cerrar los procesos anteriores.")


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
          esperar=esperar_listo, liberar=liberar_puertos, dormir=time.sleep):
    """Arranca los dos y espera; al terminar los cierra. Las pruebas cambian las piezas."""
    puertos = (PUERTO_FRONTEND, PUERTO_API)
    if any(ocupado(p) for p in puertos):
        print("Hay un dashboard abierto: lo cierro antes de abrir.", flush=True)
        liberar()
        for _ in range(50):
            if not any(ocupado(p) for p in puertos):
                break
            dormir(0.1)
    ocupados = [p for p in puertos if ocupado(p)]
    if ocupados:
        print(f"El puerto {ocupados[0]} lo usa otro programa: ciérralo y vuelve a intentarlo.")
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
