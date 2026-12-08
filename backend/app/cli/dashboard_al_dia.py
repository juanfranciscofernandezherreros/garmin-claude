"""Deja el dashboard al día y abierto: los pasos del skill dashboard-al-dia en un solo comando (spec 0073).

Uso: .venv\\Scripts\\python.exe backend\\app\\cli\\dashboard_al_dia.py [--solo-regenerar] [--sin-pull] [--no-abrir]

1. Código: git pull --ff-only. Si no avanza, lo enseña y sigue con el código que hay (nunca stash, reset ni checkout).
2. Garmin: garmin_sync.py y garmin_details.py, sin argumentos (nunca --borrar-eliminadas).
3. Generar y comprobar: generar_dashboard.py. Si falla, para.
4. Abrir: Abrir dashboard.bat si nada escucha en 127.0.0.1:5182; si el pull trajo código del dashboard, lo reinicia.

No compila las apps, no escribe en Garmin y no enseña datos de salud ni el contenido de .env.
Sale con 0 si todo está en OK y con 1 si algo ha fallado.
"""
import argparse
import os
import re
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

CLI = Path(__file__).resolve().parent
ROOT = CLI.parents[2]
PUERTO = 5182  # la API; la página está en 5180
URL = "http://127.0.0.1:5180"
# Código del dashboard abierto: si el pull lo cambia, hay que reiniciarlo
CODIGO_DASHBOARD = ("ui/", "frontend/", "backend/app/")
COMPROBACIONES = ("dashboard.html generado", "dashboard: OK", "navegador: OK")
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}


def titulo(n, texto):
    print(f"\n[{n}/4] {texto}", flush=True)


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


def git(*args):
    codigo, lineas = ejecutar(["git", *args], enseñar=False)
    return codigo, lineas


def python(script):
    return ejecutar([sys.executable, str(CLI / script)])


def escucha():
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex(("127.0.0.1", PUERTO)) == 0


def responde(espera=20):
    """Espera a que el dashboard local conteste con 200."""
    fin = time.time() + espera
    while time.time() < fin:
        try:
            with urllib.request.urlopen(URL, timeout=5) as r:
                if r.status == 200:
                    return True
        except OSError:
            pass
        time.sleep(0.75)
    return False


def abrir_dashboard():
    subprocess.Popen(["cmd", "/c", "start", "", "Abrir dashboard.bat"], cwd=ROOT)


def cerrar_dashboard():
    """Cierra los programas del dashboard abierto (como la regla pasar-a-main). Devuelve cuántos ha cerrado."""
    # Solo procesos de Python: así el propio PowerShell, que lleva los nombres en su orden, no se cierra a sí mismo.
    # notas_local.py es el programa anterior a la spec 0091: puede seguir abierto la primera vez.
    ps = ("$p = Get-CimInstance Win32_Process | Where-Object { $_.Name -like 'python*' -and "
          "($_.CommandLine -like '*servidor_local.py*' -or $_.CommandLine -like '*app.main:app*' -or "
          "$_.CommandLine -like '*frontend*serve.py*' -or $_.CommandLine -like '*notas_local.py*') }; "
          "foreach ($x in $p) { Stop-Process -Id $x.ProcessId -Force -Confirm:$false -ErrorAction SilentlyContinue }; "
          "@($p).Count")
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    try:
        return int(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return 0


def paso_codigo(res):
    titulo(1, "Trayendo el código de main...")
    _, estado = git("status", "-sb")
    print("   " + (estado[0] if estado else "(sin estado)"))
    _, antes = git("rev-parse", "HEAD")
    codigo, salida = git("pull", "--ff-only")
    for linea in salida[-10:]:
        print("   " + linea)
    if codigo != 0:
        _, cambiados = git("status", "--short")
        print("   *** git pull no ha podido avanzar. No se toca nada (sin stash, reset ni checkout).")
        if cambiados:
            print("   Ficheros cambiados:")
            for f in cambiados:
                print("     " + f)
        res["fallos"].append("git pull no ha avanzado: el código no es el último de main")
        res["codigo"] = "no se ha podido traer (se sigue con el que hay)"
        return []
    _, despues = git("rev-parse", "HEAD")
    if antes == despues:
        res["codigo"] = "ya estaba al día"
        return []
    _, ficheros = git("diff", "--name-only", f"{antes[0]}..{despues[0]}")
    res["codigo"] = f"traído código nuevo ({len(ficheros)} ficheros)"
    return ficheros


def paso_garmin(res):
    titulo(2, "Sincronizando Garmin...")
    codigo, salida = python("garmin_sync.py")
    sync = next((l for l in salida if l.startswith("Sync OK")), None)
    if codigo != 0:
        res["fallos"].append("la sincronización ha fallado (se sigue con lo guardado)")
        if any("tokens" in l.lower() or "garmin_login" in l for l in salida):
            print("   *** Faltan los tokens de Garmin o han caducado: ejecuta tú backend\\app\\cli\\garmin_login.py en tu terminal.")
        res["garmin"] = "ha fallado; el dashboard usa lo guardado"
    else:
        res["garmin"] = sync or "hecha"
        borradas = re.search(r"(\d+) que ya no están en Garmin", sync or "")
        if borradas and int(borradas.group(1)):
            res["avisos"].append(f"{borradas.group(1)} actividades ya no están en Garmin. No se han borrado: "
                                 "solo se borran con --borrar-eliminadas y si lo confirmas.")
        print()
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


def paso_generar(res):
    titulo(3, "Generando y comprobando el dashboard...")
    codigo, salida = python("generar_dashboard.py")
    texto = "\n".join(salida)
    faltan = [c for c in COMPROBACIONES if c not in texto]
    errores = [l.strip() for l in salida if re.match(r"\s*ERROR\b", l)]
    # Las comprobaciones escriben «nombre: OK» en minúsculas («Aviso: …» no es una comprobación)
    malas = [l.strip() for l in salida if re.match(r"^[a-z]+: (?!OK)", l)]
    entrenador = [l.strip() for l in salida if "no se pudo generar el resumen del entrenador" in l]
    res["comprobaciones"] = [l.strip() for l in salida if re.match(r"^[a-z]+: ", l)]
    if codigo != 0 or faltan or errores or malas or entrenador:
        if codigo != 0:
            res["fallos"].append(f"generar_dashboard.py ha salido con {codigo}")
        if faltan:
            res["fallos"].append("falta en la salida: " + ", ".join(faltan))
        res["fallos"].extend(malas + errores + entrenador)
        return False
    return True


def paso_abrir(res, ficheros):
    titulo(4, "Abriendo el dashboard...")
    cambia = [f for f in ficheros if f.startswith(CODIGO_DASHBOARD)]
    if not escucha():
        abrir_dashboard()
        accion = "abierto"
    elif cambia:
        print("   El código del dashboard ha cambiado: lo reinicio.")
        cerrar_dashboard()
        time.sleep(1)
        abrir_dashboard()
        accion = "reiniciado con el código nuevo"
    else:
        accion = "ya estaba abierto: recarga la página"
    if responde():
        res["abierto"] = f"{URL} ({accion})"
    else:
        res["fallos"].append(f"{URL} no responde")
        res["abierto"] = "no responde"


def resumen(res):
    print("\n" + "=" * 60)
    print("Resumen")
    for clave, nombre in (("codigo", "Código"), ("garmin", "Garmin"), ("detalles", "Detalles"),
                          ("abierto", "Dashboard")):
        if clave in res:
            print(f"  {nombre}: {res[clave]}")
    if res.get("comprobaciones"):
        print("  Comprobaciones: " + " · ".join(res["comprobaciones"]))
    for a in res["avisos"]:
        print("  Aviso: " + a)
    for f in res["fallos"]:
        print("  *** " + f)
    print("  Todo en OK." if not res["fallos"] else "  Hay fallos: revisa los mensajes de arriba.")


def main():
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Deja el dashboard al día y abierto (spec 0073).")
    ap.add_argument("--solo-regenerar", action="store_true", help="no sincroniza con Garmin")
    ap.add_argument("--sin-pull", action="store_true", help="no trae el código de main")
    ap.add_argument("--no-abrir", action="store_true", help="no abre ni reinicia el dashboard")
    args = ap.parse_args()

    res = {"fallos": [], "avisos": []}
    ficheros = []
    if args.sin_pull:
        res["codigo"] = "no se ha traído (--sin-pull)"
    else:
        ficheros = paso_codigo(res)
    if args.solo_regenerar:
        res["garmin"] = "sin sincronizar (--solo-regenerar)"
    else:
        paso_garmin(res)
    if not paso_generar(res):
        res["fallos"].append("el dashboard no se ha dado por bueno; no se abre")
        resumen(res)
        return 1
    if args.no_abrir:
        res["abierto"] = "no se abre (--no-abrir)"
    else:
        paso_abrir(res, ficheros)
    resumen(res)
    return 1 if res["fallos"] else 0


if __name__ == "__main__":
    sys.exit(main())
