"""Recalcular las dos semanas siguientes (spec 0103) con reglas fijas, sin IA. Sin base ni red.

Parte siempre de los kilómetros originales («orig»), así que pulsar dos veces no recorta dos veces. Solo cambia los
rodajes y las tiradas (y la calidad en amarillo), nunca la carrera ni las dos semanas antes de la media.
"""
import re
from datetime import date, timedelta

from app.domain.calculations.actividad import run_js

INTOCABLE_DESDE = "2027-03-22"
RITMO_SUAVE, RITMO_MEDIA, UMBRAL = (460, 420), (370, 365), (355, 345)  # s/km: (lento, rápido)


def _iso(f):
    return f.isoformat()


def semaforo(registros, hoy):
    """El peor color de los registros de los tres últimos días (las mismas reglas que la web)."""
    desde = _iso(date.fromisoformat(hoy) - timedelta(days=3))
    color = "verde"
    for r in registros:
        if not desde <= r["fecha"] <= hoy:
            continue
        d = r["datos"]
        if (d.get("dolor") or 0) >= 5 or d.get("enfermo"):
            return "rojo"
        if ((d.get("dolor") or 0) >= 3 or (d.get("sueno") is not None and d["sueno"] < 6) or (d.get("fatiga") or 0) >= 7
                or (d.get("energia") is not None and d["energia"] <= 3) or (d.get("estres") or 0) >= 8):
            color = "amarillo"
    return color


def _es_carrera(a):
    """Las actividades de la base llevan el tipo de Garmin en «activityType»; las del dashboard, en «type»."""
    return run_js(a.get("type") or (a.get("activityType") or {}).get("typeKey"))


def _original(dia):
    return dia.get("orig") or {k: dia.get(k) for k in ("t", "label", "km", "st")}


def _corre(o):
    return o.get("t") in ("e", "l", "q") and (o.get("km") or 0) > 0


def _numero(k):
    return f"{k:g}".replace(".", ",")


def _ajustado(dia, km, color, motivo):
    """El día con `km` kilómetros; igual al original si no hay nada que cambiar."""
    o = _original(dia)
    base = {k: v for k, v in dia.items() if k != "orig"}
    suavizar = color == "amarillo" and o["t"] == "q"
    if km == o["km"] and not suavizar:
        return {**base, **o}
    etiqueta = o["label"]
    if suavizar:
        etiqueta = f"Rodaje suave {_numero(km)} km (en lugar de la calidad)"
    else:
        etiqueta = re.sub(r"\b[\d,]+ km\b", f"{_numero(km)} km", etiqueta)
    pasos = [["Recalculado", f"{_numero(km)} km en lugar de {_numero(o['km'])}: {motivo}"],
             ["Distancia y tiempo", f"{_numero(km)} km · unos {round(km * 7.35)} min"],
             ["Parte principal", "Rodaje suave continuo"], ["Ritmo", "7:00–7:40/km"]]
    pasos += [p for p in (o.get("st") or []) if p[0] == "Fuerza"]
    return {**base, "t": "e" if suavizar else o["t"], "label": etiqueta, "km": int(km) if km == int(km) else km,
            "st": pasos, "orig": o}


def proponer(plan, actividades, registros, hoy):
    """{estado, motivo, cumplimiento, semaforo, cambios: [{fecha, antes, despues}], semanas: [semana]}."""
    h = date.fromisoformat(hoy)
    lunes = h - timedelta(days=h.weekday())
    semanas = {w["lunes"]: w for w in plan["semanas"]}
    ref = semanas.get(_iso(lunes - timedelta(days=7)))
    hecho = sum((a.get("distance") or 0) / 1000 for a in actividades
                if _es_carrera(a) and _iso(lunes - timedelta(days=7)) <= a["startTimeLocal"][:10] < _iso(lunes))
    previsto = (ref or {}).get("km") or 0
    ratio = hecho / previsto if previsto else 1
    color = semaforo(registros, hoy)
    cumplimiento = round(ratio * 100) if previsto else None
    salida = {"estado": "sin_cambios", "cumplimiento": cumplimiento, "semaforo": color, "cambios": [], "semanas": [],
              "motivo": f"Semana pasada: {cumplimiento} % de los km. Semáforo {color}." if previsto
              else f"Sin semana anterior con km. Semáforo {color}."}
    if color == "rojo":
        salida["estado"] = "parar"
        salida["motivo"] += " Para y no lo compenses; si no se va, consulta a un profesional sanitario."
        return salida

    corrida = any(_es_carrera(a) and a["startTimeLocal"][:10] == hoy for a in actividades)
    for n in range(2):
        inicio = lunes + timedelta(days=7 * n)
        fechas = [_iso(inicio + timedelta(days=i)) for i in range(7)]
        dias = {f: plan["dias"][f] for f in fechas if f in plan["dias"]}
        total = sum(o["km"] for o in map(_original, dias.values()) if _corre(o))
        if not total:
            continue
        if ratio >= 0.9:
            # Volver de golpe a lo previsto tras un recorte sería subir más de un 10 %
            tope = hecho * 1.1 ** (n + 1) if (ref or {}).get("km_orig") else total
        elif ratio >= 0.6:
            tope = hecho * 1.1 ** n
        else:
            tope = hecho * 1.1 ** (n + 1)
        factor = max(0.5, min(1.0, tope / total))
        if color == "amarillo":
            factor = max(0.5, factor * 0.75)
        nuevos = dict(dias)
        for f, dia in dias.items():
            o = _original(dia)
            if f < hoy or (f == hoy and corrida) or f >= INTOCABLE_DESDE or not _corre(o):
                continue
            calidad = o["t"] == "q" and color != "amarillo"  # sin amarillo, la calidad se queda (o vuelve) como estaba
            if calidad and "orig" not in dia:
                continue
            km = o["km"] if calidad or factor >= 0.99 else max(2, round(o["km"] * factor * 2) / 2)
            nuevo = _ajustado(dia, km, color, salida["motivo"])
            if (nuevo.get("label"), nuevo.get("km")) != (dia.get("label"), dia.get("km")):
                nuevos[f] = nuevo
                salida["cambios"].append({"fecha": f, "antes": dia, "despues": nuevo})
        semana = semanas.get(fechas[0])
        if semana and nuevos != dias:
            w = {k: v for k, v in semana.items() if k not in ("km_orig", "larga_orig")}
            suma = round(sum(d.get("km") or 0 for d in nuevos.values() if d.get("t") in ("e", "l", "q", "r")), 1)
            largas = [d.get("km") or 0 for d in nuevos.values() if d.get("t") == "l"]
            w.update(km=suma, larga=max(largas) if largas else semana.get("larga"))
            if any("orig" in d for d in nuevos.values()):
                w.update(km_orig=semana.get("km_orig", semana.get("km")),
                         larga_orig=semana.get("larga_orig", semana.get("larga")))
            salida["semanas"].append(w)
    if salida["cambios"]:
        salida["estado"] = "propuesta"
    return salida


def _paso(tipo, fin, valor, ritmo=None):
    p = {"tipo": tipo, "fin": fin, "valor": valor}
    if ritmo:
        p["ritmo"] = {"lento": ritmo[0], "rapido": ritmo[1]}
    return p


def _rep(veces, *pasos):
    return {"tipo": "repeat", "repeticiones": veces, "pasos": list(pasos)}


def _km(v, ritmo=RITMO_SUAVE, tipo="interval"):
    return _paso(tipo, "distance", round(v * 1000), ritmo)


def pasos_garmin(dia):
    """Los pasos de Garmin de un día de carrera del plan (dia: {t, label, km, st})."""
    total, titulo = float(dia["km"]), dia["label"]
    parte = next((t for n, t in (dia.get("st") or []) if n == "Parte principal"), "")
    calienta = _km(2, None, "warmup")

    def enfria(v):
        return _km(max(v, 0.5), None, "cooldown")

    if m := re.search(r"Club: (\d+)×(\d+)", titulo):
        veces, metros = int(m[1]), int(m[2])
        return [calienta, _rep(veces, _paso("interval", "distance", metros),
                               _paso("recovery", "time", 120 if metros >= 1000 else 90)),
                enfria(total - 2 - veces * metros / 1000)]
    if dia["t"] == "q" and parte.startswith("La sesión"):
        return [calienta, _paso("interval", "distance", round((total - 3) * 1000)), enfria(1)]
    if m := re.search(r"(\d+) × (\d+) min a umbral", parte):
        veces, minutos = int(m[1]), int(m[2])
        return [calienta, _rep(veces, _paso("interval", "time", minutos * 60, UMBRAL), _paso("recovery", "time", 120)),
                enfria(total - 2 - veces * (minutos + 2) / 6)]
    if m := re.search(r"(\d+) × (\d+) min en subida", parte):
        veces, minutos = int(m[1]), int(m[2])
        return [calienta, _rep(veces, _paso("interval", "time", minutos * 60),
                               _paso("recovery", "time", minutos * 60 + 30)),
                enfria(total - 2 - veces * minutos * 2.3 / 7)]
    if m := re.search(r"(\d+) × (\d+) km a ritmo de media", parte):
        veces, cada = int(m[1]), int(m[2])
        return [calienta, _rep(veces, _km(cada, RITMO_MEDIA), _paso("recovery", "time", 120)),
                enfria(total - 2 - veces * cada)]
    if m := re.search(r"([\d,]+) km suaves y 4 rectas", parte):
        suaves = float(m[1].replace(",", "."))
        return [_km(suaves), _rep(4, _paso("interval", "distance", 80), _paso("recovery", "time", 60)),
                enfria(total - suaves - 0.5)]
    if m := re.search(r"(\d+) km suaves y los últimos (\d+) km a ritmo de media", parte):
        return [_km(int(m[1])), _km(int(m[2]), RITMO_MEDIA)]
    if parte.startswith("7 km suaves, 3 km a ritmo de media"):
        return [_km(7), _km(3, RITMO_MEDIA), _km(2), _km(3, RITMO_MEDIA), _km(2)]
    return [_km(total)]
