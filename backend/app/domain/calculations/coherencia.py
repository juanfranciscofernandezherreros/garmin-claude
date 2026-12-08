"""Contradicciones entre pestañas (spec 0063). Traslado de coherencia() de ui/plan.js (spec 0089, T015),
sin cambios de lógica ni de frases. Solo stdlib. Equivalencia probada con casos_plan_resto.json.
"""
import json
import re

from app.domain.calculations.formato_es import fN
from app.domain.calculations.plan_diario import _semana_con_carrera, dia_plan, nut_dia
from app.domain.calculations.plan_semana import fin_semana, mas_dias

# Fases del plan que tienen color en la pestaña Plan
FASES_CON_COLOR = ("Puesta a punto", "Recuperación", "Afinado", "Base", "Descarga", "Específica", "Específico",
                   "Transición", "Pico específico", "Competición", "Carrera")
_OBJETIVO = re.compile(r'objetivo[^.;"\]]{0,40}?(?<![\d:])([12]:[0-5]\d)(?![\d:])', re.IGNORECASE | re.ASCII)


def _json(v):
    return json.dumps(v, ensure_ascii=False, separators=(",", ":"))


def _dm(fecha):
    return fecha[8:] + "/" + fecha[5:7]


def coherencia(pl, hoy):
    """Las contradicciones, en frases. Km, larga y textos de días solo se miran desde la semana en curso."""
    semanas, carreras, tx = pl["weeks"], pl["races"], pl["textos"]
    m = dia_plan(semanas, carreras, pl.get("dias"))
    errores = []

    def comida(k):
        return nut_dia(k, m[k], semanas, carreras, tx.get("sin_deficit"), tx.get("nutricion_diaria"))

    for r in carreras:
        if m.get(r["fecha"]) and not comida(r["fecha"])["why"]:
            errores.append(f"{_dm(r['fecha'])}: hay carrera y la comida sale con déficit")

    for w in semanas:
        ds = [mas_dias(w["lunes"], i) for i in range(7)]
        semana = f"Semana del {_dm(w['lunes'])}"
        if w["fase"] not in FASES_CON_COLOR:
            errores.append(f"{semana}: la fase «{w['fase']}» no tiene color")
        for k in ds:
            if m.get(k) and comida(k)["why"] == "semana de carrera" and not _semana_con_carrera(w, carreras):
                errores.append(f"{_dm(k)}: sale como semana de carrera y no hay ninguna")
        if fin_semana(w["lunes"]) < hoy:
            continue
        suma = sum((m.get(k) or {}).get("km") or 0 for k in ds)
        if abs(suma - w["km"]) > 0.05:
            errores.append(f"{semana}: los días suman {fN(suma, 1)} km y la semana dice {fN(w['km'], 1)}")
        larga = max([0] + [m[k].get("km") or 0 for k in ds if m.get(k) and m[k].get("t") == "l"])
        if abs(larga - (w.get("larga") or 0)) > 0.05:
            errores.append(f"{semana}: la tirada larga del calendario es de {fN(larga, 1)} km "
                           f"y la semana dice {fN(w.get('larga') or 0, 1)}")

    bloques = sorted(tx.get("bloques") or [], key=lambda b: b["desde"])
    if not bloques:
        errores.append("El plan no tiene bloques")
    for anterior, b in zip(bloques, bloques[1:]):
        if b["desde"] != mas_dias(anterior["hasta"], 1):
            errores.append(f"Bloques «{anterior['nombre']}» y «{b['nombre']}»: hay un hueco o se solapan")
    if bloques and (bloques[0]["desde"] > semanas[0]["lunes"]
                    or bloques[-1]["hasta"] < fin_semana(semanas[-1]["lunes"])):
        errores.append("Los bloques no cubren todas las semanas del plan")

    # Textos: carreras retiradas y objetivos de media que ya no valen
    objetivo = tx["objetivo"]
    resto = {k: v for k, v in tx.items() if k not in ("objetivo", "carreras", "zara_km")}
    detalle = pl.get("detail") or {}
    sitios = [("objetivo", objetivo["texto"]), ("semana tipo y textos", _json(resto))]
    for w in semanas:
        if fin_semana(w["lunes"]) >= hoy:
            pasos = detalle.get(w["n"]) or detalle.get(str(w["n"])) or []
            sitios.append((f"semana del {_dm(w['lunes'])}",
                           _json([w.get("clave"), w.get("cuestas"), w.get("carrera"), pasos])))
    for k in m:
        if k >= hoy:
            sitios.append((f"día {_dm(k)}", _json([m[k].get("label"), m[k].get("st") or []])))
    for sitio, texto in sitios:
        for retirada in objetivo.get("retiradas") or []:
            if retirada.lower() in texto.lower():
                errores.append(f"Texto de {sitio}: nombra «{retirada}», que ya no está en el plan")
        for hallado in _OBJETIVO.finditer(texto):
            if hallado.group(1) != objetivo["media"]:
                errores.append(f"Texto de {sitio}: objetivo {hallado.group(1)} y el vigente es {objetivo['media']}")
    return list(dict.fromkeys(errores))
