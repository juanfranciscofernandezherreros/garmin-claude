"""Prepara el paquete de la Lambda del panel en infra/build/paquete (spec 0103, D2, T051).

Uso, desde la carpeta del proyecto:  .\\.venv\\Scripts\\python.exe infra\\construir.py

- Copia backend/app (sin cachés ni pruebas).
- Instala solo lo que la API necesita en Lambda (FastAPI, pydantic y pg8000), con las versiones y los hashes de
  backend/requirements.lock, en ruedas para Linux arm64 y Python 3.14. garminconnect, pypdf y uvicorn no van:
  Garmin para sincronizar va también (D5); escribir en Garmin, el PDF y el servidor local solo se usan en el PC (E4).
No sube nada ni toca AWS: eso lo hace el despliegue (infra/README.md).
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
LOCK = RAIZ / "backend" / "requirements.lock"
DESTINO = RAIZ / "infra" / "build"
PAQUETE = DESTINO / "paquete"
PAQUETES = ("annotated-doc", "annotated-types", "anyio", "asn1crypto", "fastapi", "idna", "opentelemetry-api", "pg8000",
            "pydantic",
            "pydantic-core", "python-dateutil", "scramp", "six", "starlette", "typing-extensions",
            "typing-inspection", "tzdata",
            # Sincronizar en producción (spec 0103, D5): garminconnect y lo que necesita
            "garminconnect", "curl-cffi", "cffi", "pycparser", "certifi", "requests", "charset-normalizer",
            "urllib3", "ua-generator",
            # Leer el PDF de entrenamientos en la nube (D6): el texto lo saca pypdf; la IA es OpenAI por HTTPS
            "pypdf")


def requisitos(lock_texto):
    """Los bloques (línea de versión y sus hashes) de PAQUETES en el lock."""
    bloques, actual = [], None
    for linea in lock_texto.splitlines():
        m = re.match(r"([a-z0-9-]+)==", linea)
        if m:
            actual = m.group(1) if m.group(1) in PAQUETES else None
            if actual:
                bloques.append(linea)
        elif actual and linea.strip().startswith("--hash="):
            bloques.append(linea)
    faltan = set(PAQUETES) - {re.match(r"([a-z0-9-]+)==", b).group(1) for b in bloques if "==" in b}
    if faltan - {"six"}:  # six solo si lo pide python-dateutil
        raise SystemExit(f"faltan en requirements.lock: {', '.join(sorted(faltan))}")
    return "\n".join(bloques) + "\n"


def main():
    if DESTINO.exists():
        shutil.rmtree(DESTINO)
    PAQUETE.mkdir(parents=True)
    fichero = DESTINO / "requirements.txt"
    fichero.write_text(requisitos(LOCK.read_text(encoding="utf-8")), encoding="utf-8")
    subprocess.run([sys.executable, "-m", "pip", "install", "--require-hashes", "--no-deps", "--only-binary=:all:",
                    "--platform", "manylinux2014_aarch64", "--python-version", "3.14", "--implementation", "cp",
                    "--target", str(PAQUETE), "-r", str(fichero)], check=True)
    # La misma disposición que el proyecto: el backend busca la raíz tres carpetas por encima de sus módulos
    # (ui/plan.js, la huella del código), así que va en backend/app y ui/plan.js junto a él.
    shutil.copytree(RAIZ / "backend" / "app", PAQUETE / "backend" / "app",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "cli"))
    (PAQUETE / "ui").mkdir()
    shutil.copy2(RAIZ / "ui" / "plan.js", PAQUETE / "ui" / "plan.js")
    (PAQUETE / "lambda_entrada.py").write_text(ENTRADA, encoding="utf-8")
    print("Paquete listo en", PAQUETE)


ENTRADA = '''"""Entrada de la Lambda del panel (spec 0103): pone backend/ en la ruta y llama a app.lambda_handler."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "backend"))

from app.lambda_handler import handler  # noqa: E402,F401
'''


if __name__ == "__main__":
    main()
