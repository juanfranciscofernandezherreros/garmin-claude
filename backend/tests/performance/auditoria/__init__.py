"""Auditoría de rendimiento (spec 0096). Solo pruebas: datos inventados y una base desechable propia."""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[4]
for _carpeta in (str(RAIZ), str(RAIZ / "backend")):
    if _carpeta not in sys.path:
        sys.path.insert(0, _carpeta)
