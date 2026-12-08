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


def fN(v, d=1):
    """fN de formato.js: decimales con coma, sin separador de miles. None o NaN → «–»."""
    if v is None or (isinstance(v, float) and v != v):
        return "–"
    return numero_es(v, d, agrupar=False)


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


DIAS_LARGOS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
DIAS_CORTOS = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
MESES_LARGOS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
                "septiembre", "octubre", "noviembre", "diciembre"]


def _pad(n):
    """pad() de formato.js: dos cifras con cero delante."""
    return f"{int(n):02d}"


def _js_round(x):
    """Math.round de JavaScript (el .5 sube)."""
    import math
    return math.floor(x + 0.5)


def fT(s):
    """Duración: «h:mm:ss» o «Xh MMm» (fT de formato.js). None cuenta como 0, como en JavaScript."""
    s = _js_round(s or 0)
    h, m = s // 3600, s % 3600 // 60
    return f"{h}h {_pad(m)}m" if h else f"{m}:{_pad(s % 60)}"


def fP(v):
    """Ritmo en «m:ss» por km a partir de m/s (fP de formato.js). Por debajo de 0,3 m/s, «–»."""
    if v is None or not v > 0.3:
        return "–"
    m = 1000 / v / 60
    return f"{int(m)}:{_pad(_js_round(m % 1 * 60) % 60)}"


def fH(h):
    """Horas como «H h MM» (fH de formato.js). None → «–»."""
    if h is None:
        return "–"
    import math
    return f"{math.floor(h)} h {_pad(_js_round(h % 1 * 60) % 60)}"
