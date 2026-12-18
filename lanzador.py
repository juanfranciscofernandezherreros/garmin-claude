"""Común a los lanzadores de la raíz (spec 0108): abrir_dashboard.py, actualizar_dashboard.py y sincronizar.py.

Sustituye a los .bat. Funciona con doble clic o con cualquier Python: si no es el del .venv del proyecto, se vuelve a
lanzar con él. Rutas relativas a esta carpeta; no lee ni muestra .env.
"""
import os
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
VENV = RAIZ / ".venv"
PYTHON_VENV = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
CLI = RAIZ / "backend" / "app" / "cli"


def _en_el_venv():
    return sys.prefix != sys.base_prefix and Path(sys.prefix).resolve() == VENV.resolve()


def asegurar_venv(guion):
    """Ejecuta `guion` con el Python del .venv; si ya es ese, prepara la consola y vuelve."""
    if not PYTHON_VENV.exists():
        print("No encuentro el entorno .venv del proyecto. Créalo siguiendo «Primera vez» del README.")
        pausar()
        sys.exit(1)
    if not _en_el_venv():
        r = subprocess.run([str(PYTHON_VENV), str(Path(guion).resolve()), *sys.argv[1:]], cwd=RAIZ)
        sys.exit(r.returncode)
    os.chdir(RAIZ)
    os.environ["PYTHONIOENCODING"] = "utf-8"
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def titulo(texto):
    """Título de la ventana en Windows; en otros sistemas no hace nada."""
    if os.name == "nt":
        try:
            import ctypes
            ctypes.windll.kernel32.SetConsoleTitleW(texto)
        except (AttributeError, OSError):
            pass


def ejecutar(orden, *argumentos, salida=None):
    """Código de salida de backend/app/cli/<orden>.py con el Python del .venv."""
    return subprocess.run([sys.executable, str(CLI / f"{orden}.py"), *argumentos], cwd=RAIZ,
                          stdout=salida, stderr=subprocess.STDOUT if salida else None).returncode


def pausar():
    """Espera una tecla si hay alguien delante; sin consola (programado, pruebas), sigue."""
    try:
        if sys.stdin and sys.stdin.isatty():
            input("Pulsa Intro para cerrar...")
    except (EOFError, OSError):
        pass
