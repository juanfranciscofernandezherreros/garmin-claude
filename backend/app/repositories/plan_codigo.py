"""Lo que el código del dashboard exige al plan (spec 0033, 0013 y 0019; fuera de comprobar.py desde la spec 0096, P3-B).

Lee ui/plan.js, que solo se conserva como referencia: los tipos de día (mapa COL) y las claves de textos que usa."""
import re
from pathlib import Path
from typing import NamedTuple

from app.repositories import connection


class Referencias(NamedTuple):
    tipos: set
    ts: set
    tf: set
    origen: str


def _claves(texto, prefijo):
    return set(re.findall(r"(?<![\w$])" + prefijo + r"\.(\w+)", texto))


def leer(codigo=None):
    ruta = Path(codigo) if codigo else connection.ROOT / "ui" / "plan.js"
    texto = ruta.read_text(encoding="utf-8")
    m = re.search(r"const COL=\{([^}]*)\}", texto)
    tipos = set(re.findall(r"(\w+)\s*:", m.group(1))) if m else set()
    return Referencias(tipos, _claves(texto, "TS"), _claves(texto, "TF"), ruta.name)
