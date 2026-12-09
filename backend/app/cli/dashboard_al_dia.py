r"""Sincroniza Garmin Connect con la base local: garmin_sync.py y garmin_details.py en un solo comando (specs 0073 y 0095).

Uso: .venv\Scripts\python.exe backend\app\cli\dashboard_al_dia.py

1. Actividades y métricas: garmin_sync.py, sin argumentos (nunca --borrar-eliminadas).
2. Detalles de las actividades nuevas: garmin_details.py.

Solo sincroniza. No genera ni compila nada (no hay HTML, APK ni apps), no trae código, no abre ni reinicia el
dashboard (eso es `Abrir dashboard.bat`), no escribe en Garmin y no enseña datos de salud ni el contenido de .env.
Sale con 0 si todo está en OK y con 1 si algo ha fallado.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

CLI = Path(__file__).resolve().parent
ROOT = CLI.parents[2]
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}


def titulo(n, texto):
    print(f"\n[{n}/2] {texto}", flush=True)


def ejecutar(cmd, enseñar=True):
    """Ejecuta un comando en la carpeta del proyecto, enseña la salida en directo y la devuelve."""
    p = subprocess.Popen(cmd, cwd=ROOT, env=ENV, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, encoding="utf-8", errors="replace")
    lineas = []
    for linea in p.stdout:
        lineas.append(linea.rstrip("\n"))
        if enseñar:
            print("   " + linea, end="", flush=True)
    p.wait()
    return p.returncode, lineas


def python(script):
    return ejecutar([sys.executable, str(CLI / script)])


def paso_garmin(res):
    titulo(1, "Sincronizando Garmin...")
    codigo, salida = python("garmin_sync.py")
    sync = next((l for l in salida if l.startswith("Sync OK")), None)
    if codigo != 0:
        res["fallos"].append("la sincronización ha fallado (se sigue con lo guardado)")
        if any("tokens" in l.lower() or "garmin_login" in l for l in salida):
            print("   *** Faltan los tokens de Garmin o han caducado: ejecuta tú backend\\app\\cli\\garmin_login.py en tu terminal.")
        res["garmin"] = "ha fallado; se sigue con lo guardado"
    else:
        res["garmin"] = sync or "hecha"
        borradas = re.search(r"(\d+) que ya no están en Garmin", sync or "")
        if borradas and int(borradas.group(1)):
            res["avisos"].append(f"{borradas.group(1)} actividades ya no están en Garmin. No se han borrado: "
                                 "solo se borran con --borrar-eliminadas y si lo confirmas.")
        titulo(2, "Descargando detalles de actividades nuevas...")
        codigo, salida = python("garmin_details.py")
        listo = next((l for l in salida if l.startswith("Listo")), None)
        if codigo != 0:
            res["fallos"].append("la descarga de detalles ha fallado")
            res["detalles"] = "ha fallado"
        else:
            res["detalles"] = listo or "hecha"
    log = ROOT / "sync.log"
    if log.exists():
        cola = log.read_text(encoding="utf-8", errors="replace").splitlines()[-20:]
        errores = [l for l in cola if " ERROR " in l or l.startswith("ERROR")]
        if errores:
            print("   Errores al final de sync.log:")
            for l in errores:
                print("     " + l)
            res["avisos"].append(f"{len(errores)} errores al final de sync.log")


def resumen(res):
    print("\n" + "=" * 60)
    print("Resumen")
    for clave, nombre in (("garmin", "Garmin"), ("detalles", "Detalles")):
        if clave in res:
            print(f"  {nombre}: {res[clave]}")
    for a in res["avisos"]:
        print("  Aviso: " + a)
    for f in res["fallos"]:
        print("  *** " + f)
    print("  Todo en OK." if not res["fallos"] else "  Hay fallos: revisa los mensajes de arriba.")


def main():
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8", errors="replace")
    res = {"fallos": [], "avisos": []}
    paso_garmin(res)
    resumen(res)
    return 1 if res["fallos"] else 0


if __name__ == "__main__":
    sys.exit(main())
