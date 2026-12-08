"""Recuperación, sincronización y pasos de la sección Hoy (spec 0089, T015). Traslado de ui/salud.js.

Sin cambios de lógica ni de textos. Solo stdlib. Equivalencia probada con casos_salud.json.
Los `??` de JavaScript son `valor if valor is not None else …`; los `||`, truthiness, igual que en el JS.
"""
import math
from datetime import date, timedelta

from app.domain.calculations.plan_diario import _redondeo_js

HV = {"BALANCED": "equilibrada", "UNBALANCED": "desequilibrada", "LOW": "baja", "POOR": "muy baja"}


def _nn(v, alternativa):
    """Operador ?? de JavaScript."""
    return alternativa if v is None else v


def _texto_js(v):
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def _media_de(a, k):
    """avgK de salud.js: media de los valores no nulos de un campo; None si no hay ninguno."""
    v = [r[k] for r in a if r.get(k) is not None]
    return sum(v) / len(v) if v else None


def _dif_media(v, ref, bueno_si_sube):
    """Diferencia con la media, redondeada a una décima; None si falta un dato."""
    if v is None or ref is None:
        return None
    d = _redondeo_js((v - ref) * 10) / 10
    return {"d": d, "bueno": d > 0 if bueno_si_sube else d < 0}


def _en_lista(a):
    """«a, b y c»."""
    return ", ".join(a[:-1]) + " y " + a[-1] if len(a) > 1 else "".join(a)


def _dia(hoy):
    return date.fromisoformat(hoy)


def recuperacion_datos(H, hoy):
    """¿Entreno como está previsto? y «Cómo estás» con los datos de salud de hoy. None si no hay salud."""
    H = H or []
    if not H:
        return None
    today = hoy
    ayer = _iso(_dia(hoy) - timedelta(days=1))

    def ultima(f):
        return next((r for r in reversed(H) if r["fecha"] <= today and f(r)), None)

    def fresca(r):
        return bool(r and r["fecha"] == today)

    def antes(r):
        return [x for x in H if x["fecha"] < r["fecha"]][-7:]

    y = next((r for r in H if r["fecha"] == ayer), None)
    last_s = ultima(lambda r: r.get("sueno_h") is not None)
    last_v = ultima(lambda r: r.get("vfc") is not None)
    last_p = ultima(lambda r: bool(r.get("fc_reposo")))
    last_b = ultima(lambda r: _nn(r.get("bb_despertar"), r.get("bb_max")) is not None)
    rhr7 = _media_de(antes(last_p), "fc_reposo") if last_p else None
    sl7 = _media_de([r for r in H if r.get("sueno_h") is not None][-8:-1], "sueno_h")
    hay = {
        "sueño": fresca(last_s),
        "VFC": fresca(last_v),
        "pulso en reposo": fresca(last_p),
        "Body Battery al despertar": fresca(last_b) and last_b.get("bb_despertar") is not None,
    }
    faltan = [k for k, v in hay.items() if not v]
    sin_datos = len(faltan) == len(hay)

    sig = []
    if hay["sueño"]:
        if last_s.get("sueno_pts") is not None and last_s["sueno_pts"] < 60:
            sig.append(f"sueño flojo ({_texto_js(last_s['sueno_pts'])}/100)")
        elif last_s["sueno_h"] < 6:
            sig.append("menos de 6 h de sueño")
    if hay["VFC"] and last_v.get("vfc_baja") and last_v["vfc"] < last_v["vfc_baja"]:
        sig.append("VFC por debajo de tu rango")
    if hay["pulso en reposo"] and rhr7 and last_p["fc_reposo"] >= rhr7 + 4:
        sig.append(f"pulso en reposo alto (+{_texto_js(_redondeo_js(last_p['fc_reposo'] - rhr7))} ppm)")
    if hay["Body Battery al despertar"] and last_b["bb_despertar"] < 50:
        sig.append(f"Body Battery bajo al despertar ({_texto_js(last_b['bb_despertar'])})")

    nivel = -1 if sin_datos else min(2, len(sig))
    if sin_datos:
        estado, titulo, texto = "neutral", "Sin datos de hoy", ("Todavía no hay sueño, VFC, pulso en reposo ni Body Battery de hoy: "
                                                                "sincroniza el reloj y después Garmin.")
    else:
        estado, titulo, texto = [
            ("ok", "Adelante con lo previsto", "Las señales de recuperación están bien."),
            ("warn", "Hazlo, pero sin apretar", "Una señal en contra: haz la sesión controlando el esfuerzo."),
            ("bad", "Rebaja: suave o descanso", "Varias señales en contra: cambia la sesión por algo suave o descansa."),
        ][nivel]

    return {
        "nivel": nivel, "estado": estado, "titulo": titulo, "texto": texto, "motivos": sig,
        "faltan": (f"Faltan datos de hoy: {_en_lista(faltan)}. La valoración solo usa el resto."
                   if not sin_datos and faltan else None),
        "sueno": ({"fecha": last_s["fecha"], "fresca": fresca(last_s), "h": last_s["sueno_h"],
                   "pts": _nn(last_s.get("sueno_pts"), None), "profundo_h": _nn(last_s.get("profundo_h"), None),
                   "rem_h": _nn(last_s.get("rem_h"), None),
                   "dif": _dif_media(last_s["sueno_h"], sl7, True) if fresca(last_s) else None} if last_s else None),
        "vfc": ({"fecha": last_v["fecha"], "fresca": fresca(last_v), "ms": last_v.get("vfc"),
                 "estado": HV.get(last_v.get("vfc_estado")) or "sin estado",
                 "baja": last_v.get("vfc_baja") or None, "alta": last_v.get("vfc_alta") or None,
                 "media7": last_v.get("vfc_7d") or None} if last_v else None),
        "pulso": ({"fecha": last_p["fecha"], "fresca": fresca(last_p), "ppm": last_p.get("fc_reposo"),
                   "media7": rhr7 or None,
                   "dif": _dif_media(last_p["fc_reposo"], rhr7, False) if fresca(last_p) else None} if last_p else None),
        "bb": {"fecha": last_b["fecha"] if last_b else None, "fresca": fresca(last_b),
               "valor": _nn(last_b.get("bb_despertar"), last_b.get("bb_max")) if last_b else None,
               "despertar": bool(last_b) and last_b.get("bb_despertar") is not None,
               "min": _nn(last_b.get("bb_min"), None) if last_b else None,
               "estresAyer": y["estres"] if y and y.get("estres") is not None else None},
    }


def _iso(d):
    return d.isoformat()


def sincronizacion_datos(sync, stats, hoy):
    """Última sincronización con Garmin, con su aviso si no es de hoy. sync: «AAAA-MM-DDTHH:MM» o None."""
    if not sync:
        return {"texto": "No hay ninguna sincronización con Garmin registrada.", "aviso": None}
    dia_txt = f"{sync[8:10]}/{sync[5:7]}"
    hay_hoy = any(r["fecha"] == hoy for r in (stats or []))
    if sync[:10] != hoy:
        aviso = "No es de hoy: sincroniza para ver los datos al día."
    else:
        aviso = None if hay_hoy else "Aún no hay datos de hoy en Garmin: sincroniza el reloj y después Garmin."
    return {"texto": f"Última sincronización con Garmin: {dia_txt} a las {sync[11:16]}", "aviso": aviso}


def pasos_datos(stats, hoy):
    """Pasos y calorías del último día con datos, medias de 7 días y días con objetivo en 30. None sin datos."""
    S = stats or []
    if not S:
        return None
    es_hoy = S[-1]["fecha"] == hoy
    t = S[-1]
    last, l7 = S[-30:], S[-8:-1]

    def avg(a, k):
        return _redondeo_js(sum(r[k] for r in a) / (len(a) or 1))

    if t["objetivo"]:
        pct = min(100, t["pasos"] / t["objetivo"] * 100)
    else:
        pct = 100 if t["pasos"] > 0 else math.nan
    return {"fecha": t["fecha"], "textoKcal": "kcal quemadas hoy" if es_hoy else "kcal quemadas ese día",
            "enCurso": "el día aún no ha terminado" if es_hoy else None,
            "pasos": t["pasos"], "objetivo": t["objetivo"], "kcal": t["kcal"], "kcal_activas": t["kcal_activas"],
            "pct": pct, "pasos7": avg(l7, "pasos"), "kcal7": avg(l7, "kcal"),
            "diasObjetivo": len([r for r in last if r["pasos"] >= r["objetivo"]]), "dias": len(last)}
