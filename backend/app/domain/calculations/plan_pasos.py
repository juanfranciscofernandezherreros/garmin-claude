"""Qué hacer en cada sesión (spec 0089, T015). Traslado de steps(), pasosBase() y huecosDelCalendario()
de ui/plan.js, sin cambios de lógica. Solo stdlib. Equivalencia probada con casos_plan_resto.json.

pl es el plan interno (weeks, races, detail, dias, textos).
"""
import re
from datetime import date, timedelta

from app.domain.calculations.plan_diario import _num, dia_plan

# Huecos que anuncian otro día (spec 0056). None: el día siguiente; el número es el de getDay() (domingo = 0)
SIGUIENTES = {"manana": None, "miercoles": 3, "jueves": 4, "sabado": 6}
_HUECO = re.compile(r"\{(\w+)\}", re.ASCII)
_HUECO_CALENDARIO = re.compile(r"\{(manana|miercoles|jueves|sabado)\}")


def _rellenar(frase, valores):
    """FR: {hueco} se sustituye por su valor; un hueco sin valor se deja para que se vea."""
    return _HUECO.sub(lambda m: _num(valores[m.group(1)]) if m.group(1) in valores else m.group(0), frase)


def _plantilla(pasos, valores=None):
    return [[a, _rellenar(b, valores or {})] for a, b in pasos]


def huecos_del_calendario(fecha, dias_plan):
    """La sesión real de «mañana» y del próximo miércoles, jueves y sábado."""
    inicio = date.fromisoformat(fecha)
    salida = {}
    for hueco, dia_semana in SIGUIENTES.items():
        n = 1
        if dia_semana is not None:
            while (inicio + timedelta(days=n)).isoweekday() % 7 != dia_semana:
                n += 1
        p = dias_plan.get((inicio + timedelta(days=n)).isoformat())
        salida[hueco] = p["label"] if p else "fuera del plan"
    return salida


def pasos(pl, p, wk, fecha=None, dias_plan=None):
    """Qué hacer en la sesión p de la semana wk. Con la fecha, rellena además los huecos del calendario."""
    base = _pasos_base(pl, p, wk)
    if not fecha or not any(_HUECO_CALENDARIO.search(x[1]) for x in base):
        return base
    if dias_plan is None:
        dias_plan = dia_plan(pl["weeks"], pl["races"], pl.get("dias"))
    return _plantilla(base, huecos_del_calendario(fecha, dias_plan))


def _pasos_base(pl, p, wk):
    tx = pl["textos"]
    ts, tf = tx["sesiones"], tx["frases"]
    t, label = p.get("t"), p.get("label", "")
    if p.get("st") is not None:
        return p["st"]
    if t == "end":
        return ts["end"]
    if t == "gym":
        ejercicios = [[x[0], re.sub(r"^3x", "2x", x[1])] if p.get("lite") else x for x in tx["gimnasio"][p["v"]]]
        if p["v"] == "L":
            return [*ts["gym_L"], *ejercicios]
        intro = _plantilla(ts["gym_intro"], {"lite": tf["gym_lite"] if p.get("lite") else "", "rutina": p["v"]})
        return [*intro, *ejercicios, *ts["gym_alarma"]]
    if t == "px":
        return ts["px_zara"] if "Zara" in label else ts["px"]
    if t == "bk":
        return ts["bk_dif"] if label.startswith("DIF") else ts["bk_cycling"]
    if t == "hx" and p.get("fv") == "soft" and "Endurance" in label:
        return ts["hx_endurance"]
    if t == "x":
        return ts["x_caminata"] if label.startswith("Caminata") else ts["x"]
    if t == "e" and label.startswith("Rodaje regenerativo"):
        return [*ts["e_regenerativo"], *(ts["e_regenerativo_core"] if "Core" in label else [])]
    if t == "e" and label.startswith("Activación opcional"):
        return ts["e_activacion_opcional"]
    if t == "e" and label.startswith("Activación"):
        return ts["e_activacion"]

    n, cuestas = wk.get("n"), wk.get("cuestas")
    suave = n in (1, 4, 8, 13, 18)
    if t == "q":
        detalle = pl.get("detail") or {}
        d = detalle.get(n) or detalle.get(str(n)) or []
        if p.get("locked"):
            return ts["q_pendiente"]
        return d if d else _plantilla(ts["q_sin_detalle"], {"label": label})
    if t == "e":
        s = _plantilla(ts["e_rodaje"], {"km": p.get("km")})
        if "rectas" in label:
            m = re.search(r"Mar: ([^.]+)", cuestas)
            s.extend(_plantilla(ts["e_rectas"], {"rectas": m.group(1) if m else tf["rectas_defecto"]}))
        if "fuerza" in label:
            s.extend(ts["e_fuerza"])
        if label.startswith("Rodaje fácil + rectas") and p.get("w") not in (0, 1, 3, 4, 8, 12, 13, 15, 17, 18, 19, 20, 21):
            s.extend(ts["e_funcional"])
        return s
    if t == "l":
        s = _plantilla(ts["l_tirada"], {"km": p.get("km")})
        media = re.search(r"(\d+) km a ritmo de media", cuestas)
        desnivel = re.search(r"\+(\d+) m", cuestas)
        if media:
            s.extend(_plantilla(ts["l_bloque"], {"km": media.group(1)}))
        if desnivel:
            s.extend(_plantilla(ts["l_ondulado"], {"m": desnivel.group(1)}))
        if "bajada controlada" in cuestas:
            s.extend(ts["l_bajadas"])
        if (p.get("km") or 0) >= 16:
            s.extend(ts["l_hidratacion"])
        return s
    if t == "hx":
        fv = p.get("fv")
        if fv in ("strong19", "gap", "up"):
            return ts["hx_" + fv]
        if fv == "soft":
            w = p.get("w")
            clave = "hx_soft_descarga" if w == 8 else "hx_soft_carrera" if w in (3, 12, 15) else "hx_soft_carga"
            return _plantilla(ts["hx_soft"], {"porque": tf[clave]})
        if "DIF" in label:
            clase = _rellenar(tf["hx_full_dif"], {"clase": label.replace("Funcional DIF: ", "Clase DIF: ", 1)})
        else:
            clase = tf["hx_full"]
        return _plantilla(ts["hx_full"], {"clase": clase})
    if t == "str":
        casa = [[x[0], re.sub(r"^3x", "2x", x[1])] if suave else x for x in tx["fuerza_casa"]]
        return [*casa, *_plantilla(ts["str_semana"], {"cuestas": cuestas})]
    if t == "r":
        clave = next((k for k in tx["carreras"] if k in label), None)
        return (tx["carreras"][clave] if clave else None) or _plantilla(ts["r_otra"], {"label": label})
    return ts["descanso"]
