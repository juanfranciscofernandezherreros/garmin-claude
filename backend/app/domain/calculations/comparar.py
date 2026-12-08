"""Comparar entrenamientos (spec 0081, T015). Traslado de ui/comparar.js: métricas por deporte, diferencias,
colores, avisos, resumen por reglas y texto para copiar en Claude.

Sin cambios de lógica ni de textos. Solo stdlib. Equivalencia probada con casos_comparar.json.
"""
import re
from datetime import date

from app.domain.calculations.formato_es import fN, fT
from app.domain.calculations.plan_diario import _redondeo_js
from app.domain.calculations.tipos_actividad import ti

# Umbrales de la tabla de interpretación (supuestos de la spec 0081)
U = {"dist": 20, "desnM": 50, "desnPct": 30, "igual": 1, "ritmoFc": 3, "barra": 50}
FAM = {
    "ritmo": {"tipos": ["running", "treadmill_running", "trail_running", "track_running", "walking", "hiking"],
              "m": ["dist", "tiempo", "ritmo", "fc", "fcmax", "desnivel", "kcal"]},
    "velocidad": {"tipos": ["cycling", "indoor_cycling", "road_biking", "mountain_biking", "gravel_cycling", "virtual_ride"],
                  "m": ["dist", "tiempo", "velocidad", "fc", "fcmax", "desnivel", "kcal"]},
    "natacion": {"tipos": ["lap_swimming", "open_water_swimming", "swimming"],
                 "m": ["dist", "tiempo", "ritmo100", "fc", "fcmax", "kcal"]},
    "sinDistancia": {"tipos": ["strength_training", "pilates", "yoga", "paddelball", "padel", "hiit", "cardio",
                               "indoor_cardio", "fitness_equipment", "breathwork"],
                     "m": ["tiempo", "fc", "fcmax", "kcal"]},
}
# Etiqueta y sentido de mejora (-1: menos es mejor, 1: más es mejor, 0: no se interpreta)
M = {"dist": ("Distancia", 0), "tiempo": ("Tiempo", 0), "ritmo": ("Ritmo medio", -1), "velocidad": ("Velocidad media", 1),
     "ritmo100": ("Ritmo medio", -1), "fc": ("FC media", -1), "fcmax": ("FC máxima", 0),
     "desnivel": ("Desnivel positivo", 0), "kcal": ("Calorías", 0)}
ART = {"dist": "la distancia", "tiempo": "el tiempo", "ritmo": "el ritmo medio", "ritmo100": "el ritmo medio",
       "velocidad": "la velocidad media", "fc": "la FC media", "fcmax": "la FC máxima", "desnivel": "el desnivel",
       "kcal": "las calorías"}


def _texto(v):
    """Un número como lo concatena JavaScript («10», no «10.0»)."""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def _mayus(t):
    return t[0].upper() + t[1:]


def _num(v):
    """cmpNum: el valor si es un número; None si no hay dato."""
    if v is None or (isinstance(v, float) and v != v):
        return None
    return v


def _gt(v, limite):
    return v is not None and v > limite


def familia_comparar(tipo):
    for k, f in FAM.items():
        if tipo in f["tipos"]:
            return k
    return "otros"


def metricas_comparar(a, b):
    f = familia_comparar(a["type"])
    if f != "otros":
        return FAM[f]["m"]
    out = ["tiempo"]
    if _gt(a.get("distance"), 0) and _gt(b.get("distance"), 0):
        out.append("dist")
    out += ["fc", "fcmax"]
    if a.get("elevationGain") is not None and b.get("elevationGain") is not None:
        out.append("desnivel")
    return out + ["kcal"]


def valor_comparar(r, k):
    """Valor de una métrica en su unidad de comparación, redondeado como se enseña; None si no hay dato."""
    campo = {"dist": "distance", "tiempo": "duration", "ritmo": "averageSpeed", "velocidad": "averageSpeed",
             "ritmo100": "averageSpeed", "fc": "averageHR", "fcmax": "maxHR", "desnivel": "elevationGain",
             "kcal": "calories"}.get(k)
    v = _num(r.get(campo)) if campo else None
    if v is None:
        return None
    if k == "dist":
        return _redondeo_js(v / 10) / 100
    if k == "ritmo":
        return _redondeo_js(1000 / v) if v > 0.3 else None
    if k == "ritmo100":
        return _redondeo_js(100 / v) if v > 0.1 else None
    if k == "velocidad":
        return _redondeo_js(v * 36) / 10
    return _redondeo_js(v)


def _signo(v):
    return "+" if v > 0 else ("−" if v < 0 else "")


def fmt_valor(k, v):
    if v is None:
        return "Sin datos"
    return {
        "dist": fN(v, 2) + " km", "tiempo": fT(v), "ritmo": fT(v) + " /km", "ritmo100": fT(v) + " /100 m",
        "velocidad": fN(v, 1) + " km/h", "fc": _texto(v) + " ppm", "fcmax": _texto(v) + " ppm",
        "desnivel": _texto(v) + " m", "kcal": _texto(v) + " kcal",
    }[k]


def fmt_dif(k, d):
    if d is None:
        return ""
    a, s = abs(d), _signo(d)
    if k in ("ritmo", "ritmo100"):
        u = "/km" if k == "ritmo" else "/100 m"
        return s + (_texto(a) + " s" + u if a < 60 else fT(a) + " min" + u)
    return s + {
        "dist": fN(a, 2) + " km", "tiempo": fT(a), "velocidad": fN(a, 1) + " km/h", "fc": _texto(a) + " ppm",
        "fcmax": _texto(a) + " ppm", "desnivel": _texto(a) + " m", "kcal": _texto(a) + " kcal",
    }[k]


def fmt_pct(p):
    if p is None:
        return "—"
    return _signo(_redondeo_js(p * 100)) + fN(abs(p), 2) + " %"


def condiciones_comparar(ref, nueva, fam):
    avisos = []
    parecidas = fam != "sinDistancia"
    if fam != "sinDistancia":
        d0, d1 = valor_comparar(ref, "dist"), valor_comparar(nueva, "dist")
        if _gt(d0, 0) and _gt(d1, 0):
            if abs(d1 - d0) / d0 * 100 > U["dist"]:
                parecidas = False
                avisos.append(f"Las distancias son muy distintas ({fN(d0, 2)} km frente a {fN(d1, 2)} km): "
                              "el ritmo y el pulso no se pueden comparar sin cautela.")
        else:
            parecidas = False
        e0, e1 = valor_comparar(ref, "desnivel"), valor_comparar(nueva, "desnivel")
        if e0 is not None and e1 is not None:
            de, base = abs(e1 - e0), max(e0, e1)
            if de > U["desnM"] and base > 0 and de / base * 100 > U["desnPct"]:
                parecidas = False
                avisos.append(f"El desnivel es muy distinto ({_texto(e0)} m frente a {_texto(e1)} m): "
                              "el terreno cambia el ritmo y el pulso.")
    return {"parecidas": parecidas, "avisos": avisos}


def comparar_actividades(a, b):
    """Comparación completa de dos actividades; la referencia es la más antigua."""
    if a["type"] != b["type"]:
        return {"comparable": False,
                "motivo": f"No son comparables: {ti(a['type'])[0]} y {ti(b['type'])[0]}. "
                          "Solo se comparan actividades del mismo deporte."}
    ref, nueva = (a, b) if a["startTimeLocal"] <= b["startTimeLocal"] else (b, a)
    fam = familia_comparar(ref["type"])
    dias = (date.fromisoformat(nueva["startTimeLocal"][:10]) - date.fromisoformat(ref["startTimeLocal"][:10])).days
    cond = condiciones_comparar(ref, nueva, fam)
    filas = []
    for k in metricas_comparar(ref, nueva):
        v0, v1 = valor_comparar(ref, k), valor_comparar(nueva, k)
        sin = v0 is None or v1 is None
        dif = None if sin else _redondeo_js((v1 - v0) * 100) / 100
        pct = None if (sin or not v0) else (v1 - v0) / v0 * 100
        direccion = M[k][1]
        if sin or not direccion:
            sentido = None
        elif (pct is not None and abs(pct) < U["igual"]) or dif == 0:
            sentido = "igual"
        else:
            sentido = "mejor" if dif * direccion > 0 else "peor"
        filas.append({"clave": k, "etiqueta": M[k][0], "ref": v0, "nueva": v1, "dif": dif, "pct": pct,
                      "sentido": sentido, "sinDatos": sin, "color": "neutral",
                      "barra": 0 if pct is None else max(-U["barra"], min(U["barra"], pct))})
    rit = next((f for f in filas if f["clave"] in ("ritmo", "velocidad", "ritmo100") and not f["sinDatos"]), None)
    ritmo_no_peor = bool(rit) and rit["pct"] is not None and rit["pct"] * M[rit["clave"]][1] >= -U["ritmoFc"]
    for f in filas:
        if not cond["parecidas"] or not f["sentido"] or f["sentido"] == "igual":
            continue
        if f is rit or (f["clave"] == "fc" and ritmo_no_peor):
            f["color"] = "ok" if f["sentido"] == "mejor" else "bad"
    return {"comparable": True, "ref": ref, "nueva": nueva, "deporte": ti(ref["type"])[0], "dias": dias,
            "parecidas": cond["parecidas"], "avisos": cond["avisos"], "filas": filas}


def _sin_punto(t):
    return t[:-1] if t.endswith(".") else t


def frase_fila(f):
    de = f"de {fmt_valor(f['clave'], f['ref'])} a {fmt_valor(f['clave'], f['nueva'])}"
    p = "" if f["pct"] is None else f", {fmt_pct(f['pct'])}"
    art = ART[f["clave"]]
    d = re.sub(r"^[+−]", "", fmt_dif(f["clave"], f["dif"]), count=1)
    if f["clave"] == "fc":
        if f["sentido"] == "mejor":
            return f"La FC media ha bajado {d} ({de}{p}) con un ritmo igual o mejor y en condiciones parecidas."
        return f"La FC media ha subido {d} ({de}{p}) con un ritmo igual o mejor y en condiciones parecidas."
    if f["color"] != "neutral":
        return f"{_mayus(art)} ha {'mejorado' if f['sentido'] == 'mejor' else 'empeorado'} {d} ({de}{p})."
    fin = "" if f["pct"] is None else f" ({fmt_pct(f['pct'])})"
    return f"{_mayus(art)} {'pasan' if f['clave'] == 'kcal' else 'pasa'} {de}{fin}."


def resumen_comparacion(c):
    """Resumen en lenguaje sencillo (2 a 5 frases), solo con las cifras de la comparación."""
    if not c or not c["comparable"]:
        return [c["motivo"] if c else "No hay comparación."]
    F = []
    dia = "1 día" if c["dias"] == 1 else f"{c['dias']} días"
    F.append(f"Comparas dos actividades de {c['deporte'].lower()} separadas por {dia}; la referencia es la más antigua.")
    if c["avisos"]:
        F.append(c["avisos"][0])
    con_color = sorted([f for f in c["filas"] if f["color"] != "neutral"], key=lambda f: -abs(f["pct"] or 0))
    for f in con_color:
        F.append(frase_fila(f))
    rit = next((f for f in c["filas"] if f["clave"] in ("ritmo", "velocidad", "ritmo100")), None)
    if rit and rit["sentido"] == "igual":
        nombre = ("La velocidad media es prácticamente la misma" if rit["clave"] == "velocidad"
                  else "El ritmo medio es prácticamente el mismo")
        F.append(f"{nombre} ({fmt_valor(rit['clave'], rit['ref'])} y {fmt_valor(rit['clave'], rit['nueva'])}).")
    elif not con_color and rit and not rit["sinDatos"] and not c["parecidas"]:
        F.append(f"{_sin_punto(frase_fila(rit))}, pero con condiciones distintas no se puede decir si es mejor o peor.")
    neutras = sorted([f for f in c["filas"] if f["color"] == "neutral" and f is not rit and not f["sinDatos"]
                      and f["pct"] is not None and abs(f["pct"]) >= U["igual"]], key=lambda f: -abs(f["pct"]))
    if neutras and len(F) < 5:
        partes = []
        for f in neutras[:2]:
            t = _sin_punto(frase_fila(f))
            partes.append(t[0].lower() + t[1:])
        F.append("Además, " + ", y ".join(partes) + ".")
    sin = [ART[f["clave"]] for f in c["filas"] if f["sinDatos"]]
    if sin and len(F) < 5:
        lista = ", ".join(sin[:-1]) + " y " + sin[-1] if len(sin) > 1 else sin[0]
        F.append(f"Sin datos de {lista} en alguna de las dos.")
    if not con_color and not c["avisos"] and not (rit and rit["sentido"] == "igual") and len(F) < 5:
        F.append("Con estas cifras no hay un cambio claro de rendimiento.")
    return F[:5]


def texto_para_claude(c):
    """Texto para pegar en Claude a mano: deporte, métricas y diferencias; sin nombre, fecha exacta ni lugar."""
    if not c or not c["comparable"]:
        return ""
    lineas = []
    for f in c["filas"]:
        if f["sinDatos"]:
            lineas.append(f"- {f['etiqueta']}: sin datos")
        else:
            lineas.append(f"- {f['etiqueta']}: {fmt_valor(f['clave'], f['ref'])} → {fmt_valor(f['clave'], f['nueva'])} "
                          f"({fmt_dif(f['clave'], f['dif']) or '0'}, {fmt_pct(f['pct'])})")
    dias = "1 día" if c["dias"] == 1 else f"{c['dias']} días"
    partes = [
        f"Compara estas dos actividades de {c['deporte'].lower()} de mi reloj Garmin y explícame en lenguaje sencillo "
        "qué ha mejorado, qué ha empeorado y qué no se puede concluir.",
        "Usa solo estos datos: no inventes métricas, no hagas predicciones ni des consejos médicos.",
        "",
        f"Primera actividad (referencia) → segunda, {dias} después:",
        *lineas,
    ]
    if c["avisos"]:
        partes += ["", "Avisos:", *["- " + a for a in c["avisos"]]]
    return "\n".join(partes)


def marcar_comparar(sel, r):
    """Marcar o desmarcar una actividad en la selección (máximo dos, mismo deporte): {sel, aviso}."""
    if any(x["activityId"] == r["activityId"] for x in sel):
        return {"sel": [x for x in sel if x["activityId"] != r["activityId"]], "aviso": None}
    if sel and sel[0]["type"] != r["type"]:
        return {"sel": sel, "aviso": f"No son comparables: {ti(sel[0]['type'])[0]} y {ti(r['type'])[0]}. "
                                     f"Elige otra actividad de {ti(sel[0]['type'])[0].lower()}."}
    if len(sel) >= 2:
        return {"sel": sel, "aviso": "Ya hay dos marcadas: desmarca una para cambiarla."}
    return {"sel": sel + [r], "aviso": None}


def aviso_comparar(lista, sel):
    """Aviso de la lista en modo de comparación; None si no hace falta."""
    if not lista:
        return "No hay actividades para comparar con estos filtros."
    if len(sel) == 1 and len([r for r in lista if r["type"] == sel[0]["type"]]) < 2:
        return (f"Solo hay una actividad de {ti(sel[0]['type'])[0].lower()} con estos filtros: "
                "hacen falta al menos dos del mismo deporte.")
    n = {}
    for r in lista:
        n[r["type"]] = n.get(r["type"], 0) + 1
    if not any(v >= 2 for v in n.values()):
        return "Hacen falta al menos dos actividades del mismo deporte para comparar."
    return None
