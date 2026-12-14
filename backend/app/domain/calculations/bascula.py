"""Pestaña Peso: mediciones de la báscula y próxima revisión (spec 0089, T015). Traslado de ui/peso.js.

Sin cambios de lógica ni de textos. Solo stdlib. Equivalencia probada con casos_bascula.json.
"""
from datetime import date, timedelta

from app.domain.calculations.plan_diario import _redondeo_js

# [clave, nombre, unidad, decimales, mejor]: mejor = «menos» (bajar es bueno), «mas» (subir es bueno) o None (neutro)
CAMPOS = [
    ("peso", "Peso", "kg", 2, "menos"),
    ("imc", "IMC", "", 1, "menos"),
    ("puntuacion", "Puntuación corporal", "", 0, "mas"),
    ("grasa", "Grasa corporal", "%", 1, "menos"),
    ("grasa_perder", "Grasa a perder", "kg", 1, "menos"),
    ("agua", "Agua", "%", 1, "mas"),
    ("visceral", "Grasa visceral", "", 0, "menos"),
    ("osea", "Masa ósea", "kg", 2, "mas"),
    ("musculo", "Músculo", "kg", 2, "mas"),
    ("proteina", "Proteína", "%", 1, "mas"),
    ("basal", "Metabolismo basal", "kcal", 0, None),
    ("edad", "Edad corporal", "años", 0, "menos"),
]
SIN_BASCULA = ("Aún no hay mediciones de la báscula.<br>Dicta los valores en el chat (o usa <code>python backend/app/cli/datos.py "
               "bascula AAAA-MM-DD peso=… grasa=…</code>) y regenera el dashboard.")


def _iso(d):
    return d.isoformat()


def proximo_lunes(dia):
    """El primer lunes desde una fecha (ella misma si es lunes)."""
    d = date.fromisoformat(dia)
    dow = d.isoweekday() % 7  # getDay() de JavaScript: domingo = 0
    return _iso(d + timedelta(days=(8 - dow) % 7))


def proxima_revision(hoy, ultima=None):
    """Próxima revisión: el primer lunes después de la última medición, y nunca antes de hoy."""
    if not ultima:
        return proximo_lunes(hoy)
    s = _iso(date.fromisoformat(ultima) + timedelta(days=1))
    return proximo_lunes(s if s > hoy else hoy)


def _redondear(v, d):
    """Math.round(v · 10^d) / 10^d de JavaScript."""
    return _redondeo_js(v * 10 ** d) / 10 ** d


def datos_bascula(mediciones, hoy):
    """Lo que enseña la pestaña Peso. mediciones: [{fecha, peso, grasa, …}] de la más antigua a la más nueva."""
    M = [m for m in (mediciones or []) if m and m.get("fecha")]
    if not M:
        return {"vacio": True, "aviso": SIN_BASCULA, "proxima": proxima_revision(hoy)}
    u = M[-1]

    def anterior(k):
        return next((m for m in reversed(M[:-1]) if m.get(k) is not None), None)

    campos = []
    for k, nombre, unidad, dec, mejor in CAMPOS:
        if u.get(k) is None:
            continue
        a = anterior(k)
        dif = _redondear(u[k] - a[k], dec) if a else None
        # estado: «ok» si mejora, «bad» si empeora, None si igual, neutro o sin anterior
        if not dif or not mejor:
            estado = None
        else:
            estado = "ok" if (dif < 0 if mejor == "menos" else dif > 0) else "bad"
        campos.append({"clave": k, "nombre": nombre, "unidad": unidad, "dec": dec, "valor": u[k], "dif": dif,
                       "desde": a["fecha"] if a else None, "estado": estado})

    def serie(k):
        return [{"fecha": m["fecha"], "y": m[k]} for m in M if m.get(k) is not None]

    return {
        "vacio": False, "fecha": u["fecha"], "mediciones": len(M), "campos": campos,
        "proxima": proxima_revision(hoy, u["fecha"]),
        "series": {k: serie(k) for k in ("peso", "musculo", "grasa", "agua")},
        "columnas": [{"clave": k, "nombre": n, "unidad": un, "dec": dec} for k, n, un, dec, _ in CAMPOS],
        "historial": list(reversed(M)),
    }
