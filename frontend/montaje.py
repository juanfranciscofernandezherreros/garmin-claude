"""Monta la web de React conectada (specs 0093 y 0095): la compila si ha cambiado. No calcula ni lee datos.

  python frontend/montaje.py dist             escribe frontend/dist/, la web conectada (GARMIN_API_ORIGIN si la API
                                              está en otro puerto)

Compila con Node solo cuando cambia el código (huella de los ficheros de entrada). Los errores salen por la salida de
error en líneas «montaje: …», que no citan datos.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
DIST = RAIZ / "dist"
SALIDAS = {"build": "dist-react"}
# tests/fixtures: src/test/render.tsx los importa y `tsc -b` los comprueba al compilar (spec 0096, P34). Sin ellos una
# copia aislada de la compilación (la medición del arranque en frío) no compilaba.
ENTRADAS = ("src", "tests/fixtures", "index.html", "vite.config.ts", "package.json", "package-lock.json",
            "tsconfig.json", "tsconfig.app.json", "tsconfig.node.json")
IGNORADOS = ("__pycache__",)
HUELLA = ".huella"
MONTADO = ".montado"  # en dist: de qué compilación y para qué API se montó (spec 0096, P21)
ORIGEN_LOCAL = re.compile(r"http://(127\.0\.0\.1|localhost):\d{1,5}")


class ErrorMontaje(Exception):
    """Con un mensaje que se puede enseñar."""


def huella(raiz=RAIZ):
    """Resumen de todo lo que decide la compilación."""
    resumen = hashlib.sha256()
    for nombre in ENTRADAS:
        entrada = raiz / nombre
        ficheros = sorted(entrada.rglob("*")) if entrada.is_dir() else [entrada]
        for fichero in ficheros:
            if fichero.is_file() and not any(p in IGNORADOS for p in fichero.relative_to(raiz).parts):
                resumen.update(fichero.relative_to(raiz).as_posix().encode() + b"\0" + fichero.read_bytes() + b"\0")
    return resumen.hexdigest()


def _npm(args, raiz):
    npm = shutil.which("npm")
    if not npm:
        raise ErrorMontaje("falta Node.js (npm): instálalo para montar la web del dashboard")
    r = subprocess.run([npm, *args], cwd=raiz, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=600)
    if r.returncode:
        raise ErrorMontaje(f"ha fallado «npm {' '.join(args)}»: ejecútalo en frontend/ para ver el error")


def asegurar(guion, raiz=RAIZ, npm=_npm):
    """La carpeta compilada de ese guion de npm, compilando solo si hace falta."""
    salida = raiz / SALIDAS[guion]
    marca = salida / HUELLA
    actual = huella(raiz)
    if marca.is_file() and marca.read_text(encoding="utf-8") == actual:
        return salida
    instalado = raiz / "node_modules" / ".package-lock.json"
    if not instalado.is_file() or instalado.stat().st_mtime < (raiz / "package-lock.json").stat().st_mtime:
        npm(["ci", "--no-audit", "--no-fund"], raiz)
    npm(["run", guion], raiz)
    marca.write_text(actual, encoding="utf-8")
    return salida


def construir_dist(destino=DIST, origen_api=None, compilado=None):
    """Deja en destino la web conectada, sin ningún dato dentro: los pide a la API.

    origen_api: la dirección de la API si no es la de siempre; solo del propio ordenador.
    """
    if origen_api and not ORIGEN_LOCAL.fullmatch(origen_api):
        raise ErrorMontaje("GARMIN_API_ORIGIN tiene que ser http://127.0.0.1:PUERTO o http://localhost:PUERTO")
    compilado = Path(compilado) if compilado else asegurar("build")
    destino = Path(destino)
    config = f"window.GARMIN_API_ORIGIN={json.dumps(origen_api)};\n" if origen_api else "// API local de siempre\n"
    marca = _marca(compilado, origen_api)
    if marca and _montado(destino, marca, config):  # ya está montada esta compilación para esta API: no se copia de nuevo
        return destino
    if destino.exists():  # es una carpeta generada: no quedan ficheros de la versión anterior
        shutil.rmtree(destino)
    shutil.copytree(compilado, destino, ignore=shutil.ignore_patterns(HUELLA))
    (destino / "config.js").write_text(config, encoding="utf-8", newline="\n")
    indice = destino / "index.html"
    html = indice.read_text(encoding="utf-8")
    # config.js es un script clásico: se ejecuta antes que el módulo de la web
    indice.write_text(html.replace("<script type=\"module\"", "<script src=\"./config.js\"></script>\n    "
                                   "<script type=\"module\"", 1), encoding="utf-8", newline="\n")
    if marca:  # lo último: una copia a medias no tiene marca y se vuelve a hacer entera
        (destino / MONTADO).write_text(marca, encoding="utf-8", newline="\n")
    return destino


def _marca(compilado, origen_api):
    """Identifica lo que se monta: la huella de su compilación y la API a la que apunta. Vacía si no hay huella."""
    try:
        return f"{(compilado / HUELLA).read_text(encoding='utf-8')}|{origen_api or ''}"
    except OSError:
        return ""


def _montado(destino, marca, config):
    """Si destino es esa misma web, completa y sin tocar."""
    try:
        return ((destino / MONTADO).read_text(encoding="utf-8") == marca
                and (destino / "config.js").read_text(encoding="utf-8") == config
                and "config.js" in (destino / "index.html").read_text(encoding="utf-8"))
    except OSError:
        return False


def main(args):
    try:
        if args in ([], ["dist"]):
            print("Frontend conectado en", construir_dist(origen_api=os.environ.get("GARMIN_API_ORIGIN")))
            return 0
    except (ErrorMontaje, subprocess.TimeoutExpired, OSError) as e:
        mensaje = str(e) if isinstance(e, ErrorMontaje) else type(e).__name__
        print(f"montaje: {mensaje}", file=sys.stderr)
        return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    for _flujo in (sys.stdout, sys.stderr):
        _flujo.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
