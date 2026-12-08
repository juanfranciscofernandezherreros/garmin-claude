"""Datos de la sección Forma (spec 0089, T015). Traslado de ui/forma.js.

Sin cambios de lógica ni de textos. Solo stdlib. Equivalencia probada con casos_forma.json.
PL es el plan resuelto, D las actividades (de la más reciente a la más antigua) y hoy «AAAA-MM-DD».
"""
import re
from datetime import date, timedelta
from functools import reduce
from operator import add

from app.domain.calculations.actividad import run_js
from app.domain.calculations.formato_es import fecha_corta, fN
from app.domain.calculations.plan_diario import _redondeo_js

LTS = [("Ritmo", "velocidad", "#f97316", 1), ("FC", "fc", "#ef4444", 2), ("Potencia", "potencia", "#8b5cf6", 3)]

ESTADOS_ENT = {"NO_STATUS": "Sin estado", "DETRAINING": "Desentrenamiento", "RECOVERY": "Recuperación",
               "MAINTAINING": "Mantenimiento", "PRODUCTIVE": "Productivo", "PEAKING": "Pico de forma",
               "OVERREACHING": "Sobrecarga", "UNPRODUCTIVE": "Improductivo", "STRAINED": "Forzado"}
EQUILIBRIOS = {"BALANCED": "Carga equilibrada", "AEROBIC_LOW_SHORTAGE": "Falta carga aeróbica baja",
               "AEROBIC_HIGH_SHORTAGE": "Falta carga aeróbica alta", "ANAEROBIC_SHORTAGE": "Falta carga anaeróbica",
               "ABOVE_TARGETS": "Por encima de los objetivos", "BELOW_TARGETS": "Por debajo de los objetivos"}
RATIOS_CARGA = {"LOW": "baja", "OPTIMAL": "óptima", "HIGH": "alta", "VERY_HIGH": "muy alta"}
NOMBRES_CARGA = {"baja": "Aeróbica baja", "alta": "Aeróbica alta", "anaerobica": "Anaeróbica"}

DS = [("5K", "t5k", 5000), ("10K", "t10k", 10000), ("Media", "media", 21097.5), ("Maratón", "maraton", 42195)]

MARCAS = [("1 km", 1000, 0), ("1 milla", 1609, 1), ("5 km", 5000, 2), ("10 km", 10000, None),
          ("15 km", 15000, None), ("Media maratón", 21097, None), ("Maratón", 42195, None)]


def puntos_umbral(pl, clave):
    """ltPts: mediciones del umbral que tienen la métrica."""
    return [r for r in (pl.get("lt") or []) if r.get(clave) is not None]


def registro_de_hace(registros, dias, hoy):
    """ago: el registro más reciente con fecha de hace «dias» días o antes; si no hay, el primero."""
    limite = (date.fromisoformat(hoy) - timedelta(days=dias)).isoformat()
    return next((r for r in reversed(registros) if r["fecha"] <= limite), registros[0])


def umbral_datos(pl):
    """Umbral de lactato: por métrica, último valor, cambios y serie. None sin mediciones."""
    mediciones = pl.get("lt") or []
    if not mediciones:
        return None
    serie_peso = pl["weight"]["series"]
    peso = (serie_peso[-1].get("kg") if serie_peso else None) or pl["weight"].get("profile")
    kpis = []
    for nombre, clave, color, i in LTS:
        p = puntos_umbral(pl, clave)
        if not p:
            continue
        ultimo, anterior, primero = p[-1], p[-2] if len(p) > 1 else None, p[0]

        def dif(x, y):
            # en ritmo, segundos por km (negativo = más rápido = mejor)
            if i == 1:
                return _redondeo_js(1000 / x["velocidad"] - 1000 / y["velocidad"])
            return x[clave] - y[clave]

        kpis.append({
            "nombre": nombre, "clave": clave, "color": color, "i": i, "ultimo": ultimo,
            "anterior": {"v": dif(ultimo, anterior), "fecha": anterior["fecha"]} if anterior else None,
            "inicio": {"v": dif(ultimo, primero), "fecha": primero["fecha"]} if len(p) > 1 else None,
            "mejor": "menos" if i == 1 else "mas" if i == 3 else None,
            "serie": [{"fecha": r["fecha"], "y": 1000 / r["velocidad"] / 60 if i == 1 else r[clave]} for r in p],
        })
    return {"fecha": mediciones[-1]["fecha"], "mediciones": len(mediciones), "peso": peso, "kpis": kpis}


def traducir_garmin(tabla, codigo):
    """«PRODUCTIVE_3» → «Productivo». Un código que no está en la tabla no se interpreta."""
    if codigo is None or codigo == "":
        return None
    return tabla.get(re.sub(r"_\d+\Z", "", str(codigo))) or f"Sin traducción ({codigo})"


def zapatillas_datos(pl):
    """Zapatillas con su límite: aviso desde el 80 % y otro al llegar al 100 %. None si no hay."""
    material = pl.get("material")
    if not material or not material.get("zapatillas"):
        return None
    pares = []
    for z in material["zapatillas"]:
        f = (z.get("km") or 0) / z["limite_km"] if z.get("limite_km") else None
        pares.append({
            "nombre": z.get("nombre"), "km": z.get("km"), "actividades": z.get("actividades"),
            "limite_km": z.get("limite_km"),
            "pct": None if f is None else min(100, _redondeo_js(f * 100)),
            "estado": "neutral" if f is None else "bad" if f >= 1 else "warn" if f >= .8 else "ok",
            "aviso": (None if f is None or f < .8 else "Han llegado al límite: toca cambiarlas" if f >= 1
                      else "Cerca del límite: ve pensando en cambiarlas"),
        })
    return {"fecha": material.get("fecha"), "pares": pares}


def estado_datos(pl):
    """Estado de entrenamiento y cargas de Garmin (sin la tendencia, spec 0070). None sin estado."""
    e = pl.get("estado")
    if e is None:
        return None
    filas = []
    if e.get("carga_aguda") is not None:
        filas.append([str(_redondeo_js(e["carga_aguda"])), "Carga reciente (aguda)"])
    if e.get("carga_cronica") is not None:
        filas.append([str(_redondeo_js(e["carga_cronica"])), "Carga habitual (crónica)"])
    r = traducir_garmin(RATIOS_CARGA, e.get("ratio_estado"))
    if e.get("ratio") is not None:
        filas.append([fN(e["ratio"], 1), "Reciente / habitual" + (" · " + r if r else "")])
    return {"fecha": e.get("fecha"), "titulo": traducir_garmin(ESTADOS_ENT, e.get("codigo")) or "Sin estado",
            "filas": filas}


def equilibrio_datos(pl):
    """Equilibrio de carga, con todas las barras en la misma escala. None sin datos."""
    b = pl.get("equilibrio")
    if b is None:
        return None
    tope = max([1] + [v for f in b["filas"] for v in (f.get("valor") or 0, f.get("max") or 0)]) * 1.05

    def pct(v):
        return _redondeo_js((v or 0) / tope * 1000) / 10

    filas = []
    for f in b["filas"]:
        valor, minimo, maximo = f.get("valor"), f.get("min"), f.get("max")
        hay = valor is not None and minimo is not None and maximo is not None
        sit = None if not hay else "por debajo" if valor < minimo else "por encima" if valor > maximo else "dentro"
        filas.append({
            "nombre": NOMBRES_CARGA.get(f["clave"]) or f["clave"],
            "valor": None if valor is None else _redondeo_js(valor), "min": minimo, "max": maximo,
            "pct": pct(valor), "desde": pct(minimo),
            "ancho": max(0, _redondeo_js((pct(maximo) - pct(minimo)) * 10) / 10),
            "situacion": sit, "estado": "neutral" if not hay else "ok" if sit == "dentro" else "warn",
        })
    return {"fecha": b.get("fecha"), "titulo": traducir_garmin(EQUILIBRIOS, b.get("codigo")), "filas": filas}


def vo2_datos(pl, hoy):
    """VO2 máx.: último valor y cambio en 3 meses y desde el primer registro. None sin datos."""
    v = pl.get("vo2") or []
    if not v:
        return None
    ultimo = v[-1]

    def cambio(x):
        return {"d": _redondeo_js((ultimo["valor"] - x["valor"]) * 10) / 10, "fecha": x["fecha"]}

    return {"valor": ultimo["valor"], "fecha": ultimo["fecha"],
            "tresMeses": cambio(registro_de_hace(v, 90, hoy)), "unAnyo": cambio(v[0]),
            "serie": [{"fecha": r["fecha"], "valor": r["valor"]} for r in v]}


def prediccion_datos(pl, hoy):
    """Predicción de carrera por distancia, con las diferencias en segundos. None sin predicciones."""
    p = pl.get("pred") or []
    if not p:
        return None
    a, hace_90, primero = p[-1], registro_de_hace(p, 90, hoy), p[0]

    def cambio(x, k):
        if x is a or not x.get(k):
            return None
        # Como en el JS: sin tiempo actual, la resta lo toma como 0
        return (a.get(k) or 0) - x[k]

    o = pl["textos"]["objetivo"]
    nota = (f"Actualizada el {fecha_corta(a['fecha'])}. Objetivo del plan para la media: {o['media']}, "
            f"que se revisa {o['revision']}. Garmin tiende a ser optimista: tómalo como techo, "
            "no como ritmo de carrera.")
    return {"fecha": a["fecha"], "nota": nota,
            "filas": [{"nombre": n, "clave": k, "metros": m, "t": a.get(k) or None,
                       "tresMeses": cambio(hace_90, k), "unAnyo": cambio(primero, k)} for n, k, m in DS],
            "serie": [{"fecha": r["fecha"], "media": r.get("media")} for r in p]}


def carreras_con_distancia(d):
    """Carreras con distancia: base de las series y de las marcas."""
    return [r for r in d if run_js(r.get("type")) and (r.get("distance") or 0) > 0]


def _media_movil(a, i):
    """Media de los cinco últimos valores hasta i, sin los nulos."""
    w = [x for x in a[max(0, i - 4):i + 1] if x is not None]
    # reduce y no sum(): sum() compensa el redondeo y el JS suma de uno en uno
    return reduce(add, w) / len(w) if w else None


def carreras_series(d):
    """Ritmo (min/km), FC media y metros por latido de cada carrera, de la más antigua a la más reciente."""
    rr = [r for r in reversed(carreras_con_distancia(d)) if (r.get("averageSpeed") or 0) > 0]
    ritmo = [1000 / r["averageSpeed"] / 60 for r in rr]
    ef = [r["averageSpeed"] * 60 / r["averageHR"] if r.get("averageHR") else None for r in rr]
    return {"inicio": [r.get("startTimeLocal") for r in rr], "ritmo": ritmo,
            "ritmoMedia": [_media_movil(ritmo, i) for i in range(len(ritmo))],
            "fc": [r.get("averageHR") for r in rr], "ef": ef,
            "efMedia": [_media_movil(ef, i) for i in range(len(ef))]}


def _maximo(actividades, clave):
    """La primera actividad con el mayor valor positivo del campo; None si ninguna lo tiene."""
    mejor = None
    for r in actividades:
        if (r.get(clave) or 0) > ((mejor or {}).get(clave) or 0):
            mejor = r
    return mejor


def marcas_datos(d):
    """Las 10 mejores de cada distancia (ap = estimada en una carrera hasta un 8 % más larga) y los récords."""
    runs = carreras_con_distancia(d)
    marcas = []
    for nombre, metros, i in MARCAS:
        lista = []
        for r in runs:
            t, ap = None, False
            if i is not None:
                fs = r.get("fs") or []
                t = fs[i] if i < len(fs) else None
            elif metros <= r["distance"] <= metros * 1.08:
                t = (r.get("duration") or 0) * metros / r["distance"]
                ap = r["distance"] > metros * 1.002
            if t:
                lista.append({"t": t, "r": r, "ap": ap})
        if lista:
            marcas.append([nombre, metros, sorted(lista, key=lambda x: x["t"])[:10]])
    return {"marcas": marcas, "longest": _maximo(runs, "distance"),
            "best": _maximo([r for r in runs if r["distance"] >= 5000], "averageSpeed"),
            "me": _maximo(d, "elevationGain"), "mc": _maximo(d, "calories"), "mv": _maximo(d, "vO2MaxValue")}


def nivel_sueno(puntos):
    """Color del sueño: ≥ 80 bueno, 60–79 regular, < 60 flojo."""
    if puntos is None:
        return "neutral"
    return "ok" if puntos >= 80 else "warn" if puntos >= 60 else "bad"
