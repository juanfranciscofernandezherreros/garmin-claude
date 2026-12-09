"""Genera dashboard.html con los datos de la base local, y los datos de las apps (APK, app nativa y reloj).

Uso: python backend\\app\\cli\\generar_dashboard.py

No sincroniza con Garmin. El cálculo es del backend (app/services); la página la monta frontend/montaje.py, que se
ejecuta aparte y recibe por su entrada lo mismo que responde la API (/dashboard y /vistas). Al final pasa las
comprobaciones del HTML.
"""
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

if __package__ in (None, ""):  # ejecutado como fichero: backend/ en la ruta
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.config.settings import RAIZ
from app.domain.errors import ErrorDashboard
from app.integrations import snapshot_files
from app.services import dashboard_service, proyeccion_vistas, vistas_service, watch_snapshot

if str(RAIZ) not in sys.path:  # comprobar.py, la herramienta de comprobaciones del repositorio
    sys.path.append(str(RAIZ))

RELOJ = RAIZ / "connectiq" / "resources" / "jsonData"
ASSETS_APP = RAIZ / "android" / "app" / "src" / "main" / "assets" / "datos.json"
MONTAJE = RAIZ / "frontend" / "montaje.py"


def leer_datos():
    filas, detalle, pl = dashboard_service.construir()
    return {"D": filas, "X": detalle, "PL": pl, "leido": datetime.now().strftime("%d/%m/%Y %H:%M")}


def vistas_pagina(datos):
    """Las vistas calculadas que la página solo pinta."""
    momento = datos.get("momento") or datetime.now()
    return vistas_service.para_pagina(vistas_service.componer(datos["D"], datos["X"], datos["PL"], momento)["views"])


def snapshot(datos):
    """Lo que la página lleva dentro: las respuestas de /dashboard y /vistas con estos datos."""
    momento = (datos.get("momento") or datetime.now()).astimezone()
    d = dashboard_service.componer_respuesta(datos["D"], datos["X"], datos["PL"], momento)
    return {"dashboard": d.model_dump(mode="json"), "vistas": vistas_service.componer(d.data, d.details, d.plan, momento)}


def pagina(datos):
    """El HTML completo del dashboard con estos datos."""
    r = subprocess.run([sys.executable, str(MONTAJE), "pagina"], input=json.dumps(snapshot(datos), ensure_ascii=False),
                       capture_output=True, text=True, encoding="utf-8", timeout=900,
                       env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    if r.returncode:  # solo se enseñan las líneas del montaje: el resto puede citar datos
        motivo = [x for x in r.stderr.splitlines() if x.startswith("montaje: ")]
        raise ErrorDashboard("No se ha podido montar la página (frontend/montaje.py)."
                             + (f" {motivo[-1]}" if motivo else ""))
    return r.stdout


def exportar_app(filas, detalle, pl, momento):
    """datos.json de la app nativa."""
    datos = proyeccion_vistas.proyectar(filas, detalle, pl, momento.strftime("%Y-%m-%dT%H:%M"), momento.strftime("%Y-%m-%d"))
    snapshot_files.escribir_app(datos, ASSETS_APP)
    print(f"datos.json de la app nativa: {len(datos['agenda'])} días del plan, {len(filas)} actividades")
    return datos


def datos_reloj(datos, carpeta=RELOJ):
    """Escribe los datos del reloj a partir de los de la app nativa. Devuelve el número de días exportados."""
    from comprobar import RELOJ_MAX_BYTES  # mismo límite que vigila comprobar.py connectiq
    ficheros, n = watch_snapshot.reloj(datos)
    snapshot_files.escribir_reloj(ficheros, carpeta, RELOJ_MAX_BYTES)
    return n


def main():
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8", errors="replace")
    import comprobar
    try:
        datos = leer_datos()
        html = pagina(datos)
    except ErrorDashboard as e:
        sys.exit(str(e))
    filas, detalle, pl = datos["D"], datos["X"], datos["PL"]
    salida = RAIZ / "dashboard.html"
    salida.write_text(html, encoding="utf-8")
    print("dashboard.html generado:", len(filas), "actividades,", round(len(html) / 1024), "KB")
    # APK (spec 0032): el www de la app es este mismo HTML más cordova.js, así la web y la APK nunca se separan
    if (RAIZ / "apk" / "config.xml").exists():
        (RAIZ / "apk" / "www").mkdir(exist_ok=True)
        (RAIZ / "apk" / "www" / "index.html").write_text(comprobar.html_apk(html), encoding="utf-8")
        print("apk/www/index.html actualizado (mismo dashboard + cordova.js)")
    # App nativa (spec 0033) y reloj (spec 0059): los mismos datos que el dashboard, ya calculados
    if (RAIZ / "android" / "app").exists():
        app = exportar_app(filas, detalle, pl, datetime.now())
        if (RAIZ / "connectiq" / "manifest.xml").exists():
            print("connectiq/resources/jsonData/ actualizado:", datos_reloj(app), "días del plan para el reloj")
    # Coherencia entre pestañas (spec 0063): se enseña, pero no impide tener el dashboard. Después, el HTML (spec 0005)
    # y en un navegador sin ventana (spec 0016): si algo falla, sale con error y «Actualizar dashboard.bat» se para.
    comprobar.coherencia(datos=pl)
    sys.exit(comprobar.dashboard(salida) or comprobar.navegador(salida))


if __name__ == "__main__":
    main()
