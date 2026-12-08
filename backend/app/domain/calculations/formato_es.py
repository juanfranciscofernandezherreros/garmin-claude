"""Formato de números y fechas en español (spec 0089, T015e). Traslado de ui/formato.js y de toLocaleString('es-ES').

Solo stdlib. Redondeo como Intl: el valor se toma en su forma decimal corta y el empate sube (en alejamiento de cero).
"""
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sept", "oct", "nov", "dic"]


def texto_js(v):
    """Un número como lo concatena JavaScript: sin «.0» en los enteros («70», no «70.0»)."""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def fR(v):
    """Valor ya redondeado con coma decimal (spec 0009). None → «–»."""
    return "–" if v is None else texto_js(v).replace(".", ",")


def numero_es(v, decimales=0, agrupar=True):
    """toLocaleString('es-ES') con los decimales dados. Agrupa miles solo desde 10 000 (regla de es-ES)."""
    if v is None:
        return "–"
    q = Decimal(repr(float(v))).quantize(Decimal(1).scaleb(-decimales), rounding=ROUND_HALF_UP)
    signo = "-" if q < 0 else ""
    partes = f"{abs(q):f}".split(".")
    entera = partes[0]
    if agrupar and abs(q) >= 10000:
        entera = f"{int(entera):,}".replace(",", ".")
    return signo + entera + ("," + partes[1] if decimales else "")


def fecha_corta(s):
    """fD de formato.js: «9 mar 99» a partir de «AAAA-MM-DD» (con o sin hora)."""
    d = date.fromisoformat(s[:10])
    return f"{d.day} {MESES[d.month - 1]} {d.year % 100:02d}"
