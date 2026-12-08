"""Las salidas sin conexión con DATOS INVENTADOS, para offline-regression.js (spec 0089, T039).

  python frontend/tests/pagina_offline.py CARPETA

Escribe en CARPETA la página de la APK (index.html), datos.json de la app nativa y los JSON del reloj.
No usa la base, Garmin ni .env.
"""
import contextlib
import io
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "backend")]
sys.dont_write_bytecode = True

import comprobar  # noqa: E402
from app.cli import generar_dashboard  # noqa: E402
from backend.tests.integration import test_snapshots  # noqa: E402
from frontend.tests.servidor_prueba import pagina_clasica  # noqa: E402


def main(carpeta):
    generar_dashboard.ASSETS_APP = carpeta / "datos.json"
    D, X, PL = test_snapshots.entradas()
    pagina = pagina_clasica({"D": D, "X": X, "PL": PL, "leido": datetime.now().strftime("%d/%m/%Y %H:%M")})
    (carpeta / "index.html").write_text(comprobar.html_apk(pagina), encoding="utf-8")
    (carpeta / "cordova.js").write_text("", encoding="utf-8")  # en la APK lo pone Cordova al compilar
    with contextlib.redirect_stdout(io.StringIO()):
        generar_dashboard.exportar_app(D, X, PL, datetime.now())
        generar_dashboard.datos_reloj(json.loads((carpeta / "datos.json").read_text(encoding="utf-8")),
                                      carpeta / "reloj")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
