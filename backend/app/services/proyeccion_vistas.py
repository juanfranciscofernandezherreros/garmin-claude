"""Proyección de las vistas de la web (specs 0089 y 0095): lo que /api/v1/vistas devuelve en `views`.

Calculada con el dominio del backend; React solo la pinta. Recibe (D, X, PL) como los del dashboard; no lee nada.
Antes era el OfflineSnapshot de las apps; la spec 0095 retiró las apps y dejó solo esta proyección conectada.
"""
import json
import math
from datetime import date, timedelta

from app.domain.calculations import actividad as ac
from app.domain.calculations import agenda as ag
from app.domain.calculations import forma_datos as fd
from app.domain.calculations import instantanea
from app.domain.calculations import nutricion as nu
from app.domain.calculations import plan_pasos, salud
from app.domain.calculations import plan_semana as ps
from app.domain.calculations.formato_es import fecha_corta, fN
from app.domain.calculations.plan_diario import _redondeo_js, dia_plan, nut_dia
from app.domain.calculations.resumen import vol_barras
from app.domain.calculations.tipos_actividad import T

# Versión del formato de las vistas: súbela si cambia lo que sirve /api/v1/vistas
VERSION = 16

# Color e icono de cada tipo de sesión y color de cada fase (ui/plan.js)
COL = {"end": "#f43f5e", "gym": "#a855f7", "rest": "#94a3b8", "str": "#8b5cf6", "hx": "#eab308", "q": "#f97316",
       "e": "#14b8a6", "l": "#6366f1", "r": "#ef4444", "px": "#ec4899", "bk": "#22c55e", "x": "#0ea5e9"}
ICO = {"end": "🫀", "gym": "💪", "rest": "", "str": "🏋️", "hx": "🔥", "q": "⚡", "e": "🏃", "l": "🛣️", "r": "🏁",
       "px": "🧘", "bk": "🚴", "x": "🥾"}
PH = {"Puesta a punto": "#0ea5e9", "Recuperación": "#14b8a6", "Afinado": "#8b5cf6", "Base": "#22c55e",
      "Descarga": "#94a3b8", "Específica": "#f97316", "Específico": "#f97316", "Transición": "#eab308",
      "Pico específico": "#ec4899", "Competición": "#ef4444", "Carrera": "#ef4444"}
PERIODOS = (30, 90, 0)


_SIN_CAMBIO = frozenset((str, int, bool, type(None)))
_LLANOS = _SIN_CAMBIO | {float}
_INFINITOS = (math.inf, -math.inf)


def _flotante(o):
    """Un float como lo escribe JavaScript: NaN e infinitos son null y los enteros no llevan «.0»."""
    if o != o or o in _INFINITOS:
        return None
    return int(o) if o.is_integer() else o


def _como_json_de_js(o):
    """Los números como los escribe JavaScript: sin «.0» en los enteros y sin NaN.

    Un solo recorrido por tipo exacto (spec 0096, P19 y P31): las listas y los diccionarios de valores simples
    (las series de cada actividad) se resuelven sin una llamada por elemento. Los subtipos raros (clases derivadas de
    dict, list o float) siguen el camino general de siempre.
    """
    t = type(o)
    if t is str or t is int or t is bool or o is None:
        return o
    if t is float:
        return _flotante(o)
    if t is dict:
        salida = {}
        for k, v in o.items():
            tv = type(v)
            salida[k if type(k) is str else str(k)] = v if tv in _SIN_CAMBIO else _flotante(v) if tv is float else _como_json_de_js(v)
        return salida
    if t is list or t is tuple:
        tipos = set(map(type, o))
        if tipos <= _SIN_CAMBIO:
            return list(o)
        if tipos <= _LLANOS:
            return [_flotante(v) if type(v) is float else v for v in o]
        return [_como_json_de_js(v) for v in o]
    if isinstance(o, dict):
        return {str(k): _como_json_de_js(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_como_json_de_js(v) for v in o]
    if isinstance(o, float):
        if math.isnan(o) or math.isinf(o):
            return None
        return int(o) if o.is_integer() else o
    return o


def _km(p):
    km = p.get("km")
    return km if isinstance(km, (int, float)) and not isinstance(km, bool) else 0


def _agenda(pl, D, M, ctx):
    semanas = {w["n"]: w for w in pl["weeks"]}
    dias = []
    for fecha in sorted(M):
        p = M[fecha]
        wk, comida = semanas.get(p.get("w")), nut_dia(fecha, p, *ctx)
        dias.append({
            "fecha": fecha, "tipo": p.get("t"), "titulo": p.get("label"), "km": _km(p), "semana": p.get("w"),
            "fase": wk["fase"] if wk else "", "color": COL.get(p.get("t")) or "#94a3b8", "icono": ICO.get(p.get("t"), ""),
            "club": ps.es_club(p), "pendiente": bool(p.get("locked")),
            "hecho": ps.sesion_hecha(p, [r for r in D if r["startTimeLocal"][:10] == fecha]),
            "macro": ps.subtitulo_fase(pl, fecha, wk), "etiqueta": ps.etiqueta_semana(wk) if wk else "",
            "kmAKm": ps.km_a_km(p),
            "pasos": [{"titulo": str(a), "texto": str(b)} for a, b in plan_pasos.pasos(pl, p, wk, fecha, M)] if wk else [],
            "comida": {"nombre": comida["name"], "color": comida["col"], "kcal": comida["kcal"], "hc": comida["hc"],
                       "motivo": comida["why"]} if comida else None,
        })
    return dias


def _hechas(D):
    hechas = {}
    for r in D:
        hechas.setdefault(r["startTimeLocal"][:10], []).append({
            "id": r["activityId"], "texto": ps.texto_hecha(r), "tipo": r.get("type"), "nombre": r.get("activityName") or "",
            "km": _redondeo_js(r["distance"] / 10) / 100 if r.get("distance") else 0,
            "duracion_s": _redondeo_js(r.get("duration") or 0), "fc": r.get("averageHR") or None,
            "hora": r["startTimeLocal"][11:16],
        })
    return hechas


def _acto(r):
    return {"id": r["activityId"], "fecha": r["startTimeLocal"], "nombre": r.get("activityName") or "",
            "km": (r.get("distance") or 0) / 1000}


def _forma(pl, D, hoy):
    marcas = fd.marcas_datos(D)

    def record(r, campo, dividir=1):
        return {**_acto(r), "valor": r[campo] / dividir if dividir != 1 else r[campo]} if r else None

    vo2 = marcas["mv"]
    return {
        "zapatillas": fd.zapatillas_datos(pl),
        "estado": fd.estado_datos(pl),
        "equilibrio": fd.equilibrio_datos(pl),
        "umbral": fd.umbral_datos(pl),
        "vo2": fd.vo2_datos(pl, hoy),
        "pred": fd.prediccion_datos(pl, hoy),
        "series": fd.carreras_series(D),
        "marcas": [{"nombre": nombre, "metros": metros,
                    "top": [{"t": e["t"], "aprox": e["ap"], **_acto(e["r"])} for e in top]}
                   for nombre, metros, top in marcas["marcas"]],
        "records": {
            "larga": record(marcas["longest"], "distance", 1000),
            "ritmo": record(marcas["best"], "averageSpeed"),
            "desnivel": record(marcas["me"], "elevationGain"),
            "calorias": record(marcas["mc"], "calories"),
            "vo2": record(vo2, "vO2MaxValue") if vo2 and vo2.get("vO2MaxValue") else None,
        },
        "salud30": [{"fecha": r["fecha"], "sueno_h": r.get("sueno_h"), "sueno_pts": r.get("sueno_pts"),
                     "nivel": fd.nivel_sueno(r.get("sueno_pts")), "vfc": r.get("vfc"), "fc_reposo": r.get("fc_reposo")}
                    for r in (pl.get("health") or [])[-30:]],
        "pasos30": [{k: r[k] for k in ("fecha", "pasos", "objetivo", "kcal", "kcal_activas") if k in r}
                    for r in (pl.get("stats") or [])[-30:]],
    }


def _combo(D, dias, tipo, hoy):
    filtradas = ac.filtrar_actividades(D, dias, tipo, hoy)
    calendario = ac.calendario_act(filtradas, D, dias, hoy)
    return {
        "totales": ac.totales_actividades(filtradas),
        "orden": {o: [r["activityId"] for r in ac.ordenar_actividades(filtradas, o)]
                  for o in ("date", "dist", "dur", "cal")},
        "semanas": {m: [{"lunes": lunes, "valor": valor} for lunes, valor in ac.volumen_semanal_act(filtradas, m)]
                    for m in ("km", "h", "n")},
        "porTipo": ac.por_tipo_act(filtradas),
        "calendario": {"desde": calendario["desde"], "hasta": hoy,
                       "dias": [{"fecha": f, "min": m, "opacidad": ac.opacidad_cal(m)}
                                for f, m in calendario["minutos"].items()]},
    }


def _detalle(r, d):
    series = d.get("s")
    s = None
    if series and series.get("t"):
        s = {k: v for k, v in series.items() if k != "sp"}
        if series.get("sp"):
            s["sp"] = ac.ritmo_detalle(series["sp"])
    kpis = [{"clave": clave, "v": v[0], "v2": v[1]} if isinstance(v, (list, tuple)) else {"clave": clave, "v": v}
            for clave, v in ac.kpis_actividad(r)]
    return {"kpis": kpis, "wx": d.get("wx") or None, "zonas": d.get("zones") or [], "s": s,
            "vueltas": d.get("laps") or [], "series": d.get("sets") or []}


def _actividad(D, X, hoy):
    periodos = []
    for dias in PERIODOS:
        tp = ac.tipos_periodo(D, dias, hoy)
        periodos.append({"dias": dias, "total": tp["total"], "tipos": [{"tipo": t, "n": n} for t, n in tp["tipos"]],
                         "combos": {t: _combo(D, dias, t, hoy) for t in ["all"] + [t for t, _ in tp["tipos"]]}})
    return {
        "tipos": {k: {"nombre": nombre, "icono": icono, "color": color} for k, (nombre, icono, color) in T.items()},
        "periodos": periodos,
        "lista": [{"id": r["activityId"], "tipo": r.get("type"), "nombre": r.get("activityName") or "",
                   "inicio": r["startTimeLocal"], "lugar": r.get("locationName") or "", "distancia": r.get("distance") or 0,
                   "duracion": r.get("duration") or 0, "kcal": r.get("calories") or 0,
                   "velocidad": r.get("averageSpeed") or 0, "fc": r.get("averageHR") or None,
                   "carrera": ac.run_js(r.get("type"))} for r in D],
        "detalle": {str(r["activityId"]): _detalle(r, X.get(str(r["activityId"])) or {}) for r in D},
    }


def _agenda_dias(pl, D, M, hoy):
    g = ag.agenda_datos(100000, hoy, D, pl.get("health"), pl.get("stats"), M)
    por_dia = ag.km_carrera_por_dia(D)

    def sesion(p, etiqueta="label"):
        return {"icono": ICO.get(p.get("t")) or "😴", etiqueta: p.get("label"), "km": p.get("km") or 0}

    def dia(x):
        k, p, h, s, valoracion = x["k"], x["p"], x["h"], x["s"], x["R"]
        return {"fecha": k, "semana": ps.lunes_de(k), "dl": ag.dia_largo(k), "esHoy": k == g["today"],
                "plan": sesion(p) if p else None,
                "v": valoracion["v"], "c": valoracion["c"], "txt": valoracion["txt"],
                "acts": [{"id": r["activityId"], "texto": ag.linea_actividad(r)} for r in x["a"]],
                "salud": ag.salud_dia(h, s) if (h or s) and k <= g["today"] else []}

    def semana(w):
        hechos, previstos = ag.agenda_semana(w, M, D, pl["weeks"], por_dia)
        fin = ps.mas_dias(w, 6)
        return {"titulo": f"Semana del {fecha_corta(w + ' 00:00')} al {fecha_corta(fin + ' 00:00')}",
                "km": f"🏃 {fN(hechos, 1)}{' de ' + str(_redondeo_js(previstos)) if previstos else ''} km"}

    return {"hoy": g["today"], "dias": [dia(x) for x in g["dias"]],
            "semanas": {w: semana(w) for w in dict.fromkeys(ps.lunes_de(x["k"]) for x in g["dias"])},
            "futuros": [{"fecha": k, "dl": ag.dia_corto(k), **sesion(M[k])} for k in g["fut"]]}


def _plan_pestana(pl, D, hoy):
    textos, tx = ps.textos_plan(pl), pl["textos"]
    inicio = date.fromisoformat(hoy)

    def faltan(fecha):
        return (date.fromisoformat(fecha) - inicio).days

    media = next((r for r in pl["races"] if r["nombre"].startswith("Media")), None)
    return {
        "objetivo": textos["objetivo"], "semanaTipo": textos["semanaTipo"], "mesDesde": textos["meses"][0],
        "mesHasta": textos["meses"][1],
        "fases": [{"fechas": f, "nombre": n, "texto": t} for f, n, t in textos["fases"]],
        "coloresFase": PH,
        "semanaActual": ps.semana_actual(pl, hoy),
        "media": {"fecha": media["fecha"], "dias": max(0, faltan(media["fecha"]))} if media else None,
        "proximas": [{"nombre": r["nombre"], "distancia": r.get("distancia"), "provisional": bool(r.get("provisional")),
                      "fecha": r["fecha"], "dias": faltan(r["fecha"])} for r in pl["races"] if faltan(r["fecha"]) >= 0],
        "cumplimiento": ps.cumplimiento(pl, D, hoy),
        "ritmos": [{"nombre": n, "ritmo": r} for n, r in tx["ritmos"]], "ritmosNota": tx.get("ritmos_nota"),
        "claves": [{"titulo": t, "texto": x} for t, x in tx["claves"]],
        "kmDia": {k: sum(r["distance"] / 1000 for r in a) for k, a in ps.carreras_por_dia(D).items()},
        "zaraKm": [{"ritmo": r, "acumulado": a, "tramo": t} for r, a, t in tx.get("zara_km") or []],
    }


def _resumen(coach):
    if not coach:
        return None

    def puntos(lista):
        return [{"icono": i, "titulo": t, "texto": x} for i, t, x in lista or []]

    return {"fecha": coach.get("date"), "titulo": coach["verdict"][1], "color": coach["verdict"][0],
            "frases": coach.get("msg_partes") or [coach.get("msg")],
            "kpi": [{"valor": v, "texto": t} for v, t in coach.get("kpi") or []],
            "prioridades": puntos(coach.get("actions")), "bien": puntos(coach.get("good")),
            "vigilar": puntos(coach.get("watch")), "notas": puntos(coach.get("info")),
            "volumen": vol_barras(coach.get("vol") or [])}


def completar(datos):
    """Añade las cifras derivadas que React solo pinta y deja los números como los escribe JavaScript."""
    return _como_json_de_js(instantanea.completar(datos))


def proyectar(D, X, PL, generado, hoy, normalizado=False):
    """Las vistas calculadas. generado: «AAAA-MM-DDTHH:MM»; hoy: «AAAA-MM-DD».

    normalizado: quien llama ya pasó (D, X, PL) por JSON (claves de texto, nada que no sea JSON) y no los reutiliza:
    se evita la segunda copia (spec 0096, P31)."""
    if normalizado:
        D, X, pl = D, X or {}, PL
    else:
        # Como en el fichero que recibía el exportador: claves de texto y nada que no sea JSON
        D, X, pl = json.loads(json.dumps([D, X or {}, PL], ensure_ascii=False))
    M = dia_plan(pl["weeks"], pl["races"], pl.get("dias"))
    ctx = (pl["weeks"], pl["races"], pl["textos"].get("sin_deficit"), pl["textos"].get("nutricion_diaria"))
    peso = pl.get("weight") or {}
    return completar({
        "version": VERSION, "generado": generado, "hoy": hoy,
        "agenda": _agenda(pl, D, M, ctx),
        "hechas": _hechas(D),
        "salud": {"recuperacion": salud.recuperacion_datos(pl.get("health"), hoy),
                  "pasos": salud.pasos_datos(pl.get("stats"), hoy),
                  "sincronizacion": salud.sincronizacion_datos(pl.get("sync"), pl.get("stats"), hoy)},
        "forma": _forma(pl, D, hoy),
        "actividad": _actividad(D, X, hoy),
        "agendaDias": _agenda_dias(pl, D, M, hoy),
        "nutricion": nu.nutricion_vista(hoy, peso.get("series"), peso.get("profile"), pl.get("stats"), pl["weeks"],
                                        pl["races"], pl.get("dias"), pl["textos"]),
        "comidaHoy": nu.comida_del_dia(hoy, M, hoy, ctx),
        # todos los días de una vez: sin «hoy», porque la app se puede abrir otro día (spec 0054)
        "calendarioComidas": nu.calendario_nutricion(hoy, M, None, ctx),
        "planPestana": _plan_pestana(pl, D, hoy),
        "semanas": [{k: w[k] for k in ("n", "lunes", "fase", "km", "larga", "clave", "cuestas", "carrera") if k in w}
                    for w in pl["weeks"]],
        "carreras": [{"fecha": r["fecha"], "nombre": r["nombre"], "distancia": r.get("distancia"),
                      "provisional": bool(r.get("provisional"))} for r in pl["races"]],
        "resumen": _resumen(pl.get("coach")),
    })
