"""Plan de cada día y su nutrición (spec 0089, T015e). Traslado de dayPlan() y nutDay() de ui/plan.js.

Sin cambios de lógica. Solo stdlib: no importa frontend, SQL, Garmin ni HTTP. La equivalencia con el JS está
probada con casos_dia.json (capturados con Node antes del traslado, backend/tests/golden/capturar_dia.js).
Emula tres comportamientos de JavaScript: Math.round (los .5 suben), toFixed(1) (en empate sube) y parseFloat.
"""
import math
import re
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal

NUT = {
    "hard": ["Duro", "#f97316", [2400, 2500], [300, 330]],
    "mid": ["Medio", "#eab308", [2100, 2100], [240, 240]],
    "easy": ["Suave", "#14b8a6", [1800, 1900], [180, 180]],
}
DIA_SUAVE_NUT = 4  # jueves, con la numeración de getDay() (domingo = 0)
_NUMERO = re.compile(r"\s*[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?")


def _redondeo_js(x):
    """Math.round de JavaScript: el .5 sube (también en negativos)."""
    return math.floor(x + 0.5)


def _un_decimal_js(x):
    """+x.toFixed(1) de JavaScript: el empate sube y se opera sobre el valor binario exacto."""
    return float(Decimal(x).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def _parse_float_js(texto):
    """parseFloat de JavaScript: lee el número del principio; NaN si no hay ninguno."""
    m = _NUMERO.match(str(texto))
    return float(m.group(0)) if m else float("nan")


def _fecha(s):
    return date.fromisoformat(s[:10])


def _iso(d):
    return d.isoformat()


def _num(x):
    """Un número como lo escribe JavaScript al concatenarlo a un texto (sin «.0» en los enteros)."""
    if isinstance(x, float) and x.is_integer():
        return str(int(x))
    return str(x)


def _rkm(rc):
    """Km de una carrera: parseFloat(distancia con coma → punto) || 0."""
    v = _parse_float_js(rc["distancia"].replace(",", ".", 1))
    return 0 if math.isnan(v) or v == 0 else v


def _calidad(w):
    """«calidad» solo cuenta si es un número (typeof === 'number')."""
    c = w.get("calidad")
    return c if isinstance(c, (int, float)) and not isinstance(c, bool) else None


def dia_plan(semanas, carreras, dias):
    """Sesión de cada fecha del plan: la semana tipo y, encima, lo que diga «dias». Devuelve {fecha: sesión}."""
    M = {}
    races = {r["fecha"]: r for r in carreras}
    for w in semanas:
        n, lg, key = w["n"], w["larga"], w["clave"]
        d0 = _fecha(w["lunes"])
        km = w["km"]

        def day(i):
            return d0 + timedelta(days=i)

        rc = races.get(_iso(day(6)))
        rkm = _rkm(rc) if rc else 0
        bike = n in (1, 4, 8, 20)
        cuarto = (not rc) and 6 <= n <= 18
        cal = _calidad(w)
        base = rkm + 3 if rc else lg
        if cal is not None:
            r = max(0, _un_decimal_js(km - base - cal))
            b = cal
            a = _redondeo_js(r * 0.55) if cuarto else r
            f = _un_decimal_js(r - a) if cuarto else 0
        else:
            rest = max(0, km - base)
            f = _redondeo_js(rest * 0.25) if cuarto else 0
            a = _redondeo_js((rest - f) * (0.5 if cuarto else 0.45))
            b = max(0, _redondeo_js(rest) - f - a)

        if n in (1, 4, 13, 16):
            o0 = {"t": "rest", "label": "Descanso / movilidad (vienes de carrera)"}
        elif n in (17, 18, 19):
            o0 = {"t": "hx", "label": "Funcional: solo tren superior y core", "km": 0, "fv": "up"}
        elif n in (0, 20, 21):
            o0 = {"t": "rest", "label": "Descanso"}
        else:  # [3,8,12,15] y el resto: funcional suave
            o0 = {"t": "hx", "label": "Funcional suave", "km": 0, "fv": "soft"}

        if n in (0, 3, 12, 15, 19):
            o3 = {"t": "rest", "label": "Descanso (semana de carrera)"}
        elif n in (1, 4, 8, 13, 20, 21):
            o3 = {"t": "rest", "label": "Descanso (semana de recuperación)"}
        elif n in (17, 18):
            o3 = {"t": "gym", "label": "Funcional: solo tren superior y core", "km": 0, "v": "L"}
        else:
            o3 = {"t": "gym", "label": "Funcional de fuerza", "km": 0, "v": "A" if n % 2 else "B", "lite": n == 16}

        if rc:
            o5 = {"t": "e", "label": "Activación: rodaje corto + rectas", "km": 3}
        elif lg:
            o5 = {"t": "l", "label": "Tirada larga", "km": lg}
        elif bike:
            o5 = {"t": "bk", "label": "DIF, Pilates o cycling suave", "km": 0}
        else:
            o5 = {"t": "rest", "label": "Descanso"}

        if rc:
            o6 = {"t": "r", "label": rc["nombre"], "km": rkm}
        elif n in (9, 10, 11, 14, 16, 17):
            o6 = {"t": "rest", "label": "Descanso total (semana de carga)"}
        else:
            o6 = {"t": "x", "label": "Libre: senderismo, bici o descanso", "km": 0}

        sesiones = [
            (0, o0),
            (1, {"t": "e", "label": "Rodaje fácil + rectas", "km": a}),
            (2, {"t": "q", "label": re.sub(r"^Mié:\s*", "", key, count=1), "km": b}),
            (3, o3),
            (4, {"t": "e", "label": "Rodaje suave", "km": f} if f else {"t": "px", "label": "Pilates", "km": 0}),
            (5, o5),
            (6, o6),
        ]
        for i, o in sesiones:
            M[_iso(day(i))] = {**o, "w": n}

    for k, v in (dias or {}).items():
        M[k] = {kk: vv for kk, vv in v.items() if kk != "nota"}
    return M


def separar_fuerza(M):
    """«Rodaje 4 km + Fuerza A» son dos actividades: la previsión queda con la carrera y la fuerza va aparte."""
    for fecha, p in M.items():
        m = re.search(r" \+ Fuerza ([AB])$", str(p.get("label") or ""))
        if m:
            M[fecha] = {**p, "label": p["label"][:m.start()], "fuerza": m[1]}
    return M


def agrupar_dias(M, sesiones, actividades):
    """Todo lo de cada fecha (spec 0099): la previsión base de dia_plan, las sesiones publicadas y lo realizado.

    Devuelve {fecha: {"base": sesión o None, "sesiones": [...], "pendientes": [...], "actividades": [...]}} con la unión
    de las fechas. `sesiones` llega en orden de incorporación; las que no constan programadas van a «pendientes».
    No cambia la previsión base: la nutrición y los kilómetros siguen saliendo de dia_plan."""
    dias = {}

    def dia(fecha):
        return dias.setdefault(fecha, {"base": M.get(fecha), "sesiones": [], "pendientes": [], "actividades": []})

    for fecha, p in M.items():
        dia(fecha)
        if p.get("fuerza"):
            dias[fecha]["sesiones"].append({"id": "fuerza-" + fecha, "fecha": fecha, "nombre": "Fuerza · 50 min",
                                            "deporte": "otro", "estado": "programado", "pasos": []})
    for s in sesiones or []:
        # La copia en Garmin de la sesión del plan (mismo día y nombre) no es otra sesión: no se cuenta dos veces
        base = M.get(s["fecha"])
        nombre = str((base or {}).get("label") or "")
        if base and base.get("fuerza"):
            nombre += f" + Fuerza {base['fuerza']}"
        copias = {nombre[:120]} | ({"Fuerza · 50 min"} if base and base.get("fuerza") else set())
        if s["estado"] == "programado" and base and s.get("nombre") in copias:
            continue
        dia(s["fecha"])["sesiones" if s["estado"] == "programado" else "pendientes"].append(s)
    for r in sorted(actividades, key=lambda r: r["startTimeLocal"]):
        dia(r["startTimeLocal"][:10])["actividades"].append(r)
    return dias


def motivo_sin_deficit(fecha, p, semanas, carreras, sin_deficit):
    """Por qué esa comida no tiene déficit: semana de carrera, o un periodo de «sin_deficit». Si no, ''."""
    w = next((x for x in semanas if x["n"] == p.get("w")), None)
    if w and _semana_con_carrera(w, carreras):
        return "semana de carrera"
    x = next((s for s in (sin_deficit or []) if s["desde"] <= fecha <= s["hasta"]), None)
    return x["motivo"] if x else ""


def _semana_con_carrera(w, carreras):
    fin = _iso(_fecha(w["lunes"]) + timedelta(days=6))
    return any(w["lunes"] <= r["fecha"] <= fin for r in carreras)


def nut_dia(fecha, p, semanas, carreras, sin_deficit, nutricion_diaria):
    """Comida de un día (nutDay de ui/plan.js). None si el día no tiene sesión."""
    if not p:
        return None
    t = p.get("t")
    if t in ("q", "l", "r"):
        tipo = "hard"
    elif t in ("hx", "e", "str", "bk", "gym", "end"):
        tipo = "mid"
    else:
        tipo = "easy"
    if tipo != "hard" and _fecha(fecha).isoweekday() % 7 == DIA_SUAVE_NUT:
        tipo = "easy"
    why = motivo_sin_deficit(fecha, p, semanas, carreras, sin_deficit)
    n = NUT[tipo]
    add = 300 if why else 0

    def rango(a):
        return "~" + _num(a[0]) if a[0] == a[1] else f"{_num(a[0])}–{_num(a[1])}"

    pers = (nutricion_diaria or {}).get(fecha)
    if pers:
        return {"type": tipo, "name": n[0], "col": n[1], "kcalN": pers["kcal"], "kcal": "~" + _num(pers["kcal"]),
                "hc": "~" + _num(pers["hc"]) + " g", "why": why, "personalizado": pers}
    return {"type": tipo, "name": n[0], "col": n[1], "kcalN": (n[2][0] + n[2][1]) / 2 + add,
            "kcal": rango([x + add for x in n[2]]), "hc": rango([x + (75 if add else 0) for x in n[3]]) + " g",
            "why": why}
