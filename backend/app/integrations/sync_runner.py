"""Lanza los programas de la sincronización (spec 0089, T028): siempre estos dos, sin ningún argumento."""
import os
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
CLI = RAIZ / "backend" / "app" / "cli"
SCRIPTS = ("garmin_sync.py", "garmin_details.py")


def ejecutar(script, segundos):
    """(código, salida, errores) de uno de SCRIPTS, con el mismo Python y sin ventana."""
    if script not in SCRIPTS:
        raise ValueError("programa no permitido")
    entorno = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    r = subprocess.run([sys.executable, str(CLI / script)], cwd=RAIZ, env=entorno, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=segundos,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return r.returncode, r.stdout, r.stderr
