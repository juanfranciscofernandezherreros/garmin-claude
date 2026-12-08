"""Conexión a la base elegida en .env (spec 0089, T008). Reutiliza plan_bd.conectar(): mismo TLS y mismos errores."""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))


def abrir():
    import plan_bd
    return plan_bd.conectar()
