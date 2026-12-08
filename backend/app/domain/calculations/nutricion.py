"""Sección Nutrición (spec 0089, T015e): traslado de nutricionVista() de ui/nutricion.js.

Sin cambios de lógica ni de textos. Solo stdlib. La equivalencia con el JS está probada con casos_nutricion.json.
Usa dia_plan y nut_dia de plan_diario, y los textos fijos de textos_nutricion.
"""
import math
from datetime import timedelta

from app.domain.calculations import textos_nutricion as tx
from app.domain.calculations.formato_es import fR, fecha_corta, numero_es
from app.domain.calculations.plan_diario import NUT, dia_plan, nut_dia
from app.domain.calculations.plan_diario import _fecha, _iso, _redondeo_js


def fx_n(v):
    """fN(v, 1) de formato.js: un decimal con coma, sin separador de miles."""
    return numero_es(v, 1, agrupar=False)


def _media(a):
    """Media redondeada como Math.round(suma / n); 0 si no hay valores."""
    return _redondeo_js(sum(a) / len(a)) if a else 0


def _rango(a):
    return "~" + str(a[0]) if a[0] == a[1] else "–".join(str(x) for x in a)


def _dia_corto(k):
    return k[8:10] + "/" + k[5:7]


def _periodos_sin_deficit(textos):
    return " y ".join(f"del {_dia_corto(s['desde'])} al {_dia_corto(s['hasta'])}" for s in (textos.get("sin_deficit") or []))


def _proyeccion(gasto, cur, meta, inicio, fin, M, ctx):
    """Kilos y fecha en que se llega a la meta, día a día, con el gasto dado (proj de nutricionVista)."""
    kg, hit, ene, dias, suma = 0.0, None, None, 0, 0.0
    d, end = _fecha(inicio), _fecha(fin)
    while d <= end:
        k = _iso(d)
        n = nut_dia(k, M.get(k), *ctx)
        if n:
            if not n["why"]:
                suma += n["kcalN"]
                dias += 1
            if cur and not hit:
                kg += (gasto - n["kcalN"]) / 7700
                if cur - kg <= meta:
                    hit = k
        if k == "2027-01-31":
            ene = kg
        d += timedelta(days=1)
    return {"hit": hit, "eneKg": ene, "inAvg": _redondeo_js(suma / dias) if dias else 0}


def nutricion_vista(hoy, pesos, perfil, stats, semanas, carreras, dias, textos):
    """Todo lo que enseña la sección Nutrición a la fecha «hoy» (AAAA-MM-DD)."""
    series = pesos or []
    cur = series[-1]["kg"] if series else perfil
    fuente = ("último pesaje · " + fecha_corta(series[-1]["fecha"] + " 00:00")) if series else "peso del perfil de Garmin"
    M = dia_plan(semanas, carreras, dias)
    ctx = (semanas, carreras, textos.get("sin_deficit"), textos.get("nutricion_diaria"))

    meta_nut = textos["objetivo"]["peso_kg"]
    meta_txt = fR(meta_nut)
    limite = math.ceil(meta_nut)

    ss = [r for r in (stats or []) if r["fecha"] < hoy and r["kcal"] > 0]
    g_all = _media([r["kcal"] for r in ss])
    g30 = _media([r["kcal"] for r in ss[-30:]])

    media = next((r for r in carreras if r["nombre"].startswith("Media")), carreras[-1])
    fin_prevision = media["fecha"]
    inicio = next((k for k in sorted(M) if not nut_dia(k, M[k], *ctx)["why"]), semanas[0]["lunes"])

    PG = _proyeccion(g_all, cur, meta_nut, inicio, fin_prevision, M, ctx)
    PP = _proyeccion(2400, cur, meta_nut, inicio, fin_prevision, M, ctx)
    fx = lambda v: numero_es(v, 1)

    def r_(a):
        return "~" + str(a[0]) if a[0] == a[1] else "–".join(str(x) for x in a)

    def prevision(P):
        return fecha_corta(P["hit"] + " 00:00") if P["hit"] else "después del " + fecha_corta(fin_prevision + " 00:00")

    return {
        "gasto": [
            [f"{numero_es(g_all)} kcal", f"Gasto medio diario según Garmin ({len(ss)} días)"],
            [f"{numero_es(g30)} kcal", "Gasto medio, últimos 30 días"],
            [f"{numero_es(PG['inAvg'])} kcal", "Lo que comerás de media en días con déficit"],
            [f"{numero_es(g_all - PG['inAvg'])} kcal", "Déficit medio diario (gasto Garmin)"],
            [f"{fx((g_all - PG['inAvg']) * 7 / 7700)} kg", "Pérdida por semana (gasto Garmin)"],
        ],
        "escenarios": [
            [nombre, f"{numero_es(g)} kcal",
             f"{fx(min(P['eneKg'] or 0, (cur or 0) - meta_nut))} kg",
             f"{fx(max(meta_nut, cur - (P['eneKg'] or 0))) if cur else '–'} kg",
             prevision(P)]
            for nombre, g, P in [("Según Garmin", g_all, PG), ("Prudente (Garmin suele sobrestimar)", 2400, PP)]
        ],
        "meta": meta_txt,
        "notaGasto": (f"Cálculo: (gasto − lo que comes) ÷ 7700 kcal por kg, desde el primer día con déficit. "
                      f"Sin déficit en semanas de carrera ni en los periodos marcados en el plan. Al llegar a {meta_txt} kg "
                      f"pasas a comer para mantener. Es una estimación: el peso real dirá si hay que ajustar."),
        "kpis": [
            [f"{fR(cur)} kg", "Peso actual", fuente],
            [f"< {limite} kg", "Objetivo",
             f"Plan: {textos['objetivo']['peso_plazo']} · previsión: {prevision(PG)}"],
            [f"{fx_n(max(0, cur - meta_nut)) if cur else '–'} kg", f"Faltan (hasta {meta_txt})",
             f"Plan: {textos['objetivo']['peso_ritmo']} · previsto ~{fx(max(0, (g_all - PG['inAvg']) * 7 / 7700))} kg por semana"],
            ["~140 g", "Proteína diaria", "y ~65 g de grasa, todos los días"],
        ],
        "tipos": [
            {"col": NUT[t][1], "nombre": NUT[t][0], "cuando": w, "con": r_(NUT[t][2]),
             "sin": ("~" + str(NUT[t][2][0] + 300)) if NUT[t][2][0] == NUT[t][2][1]
             else "–".join(str(x + 300) for x in NUT[t][2]),
             "hc": r_(NUT[t][3]) + " g"}
            for t, w in tx.CUANDO
        ],
        "notaTipos": (f"Sin déficit: semanas de carrera y {_periodos_sin_deficit(textos) or 'ningún otro periodo'}. "
                      f"Media semanal con déficit: ~2100 kcal frente a un gasto estimado de ~2400."),
        "peso": [{"fecha": s["fecha"], "kg": s["kg"]} for s in series],
        "sinPeso": tx.SIN_PESO,
        "menus": [{"titulo": tx.MENUS[t][0], "items": tx.MENUS[t][1]} for t in ("hard", "mid", "easy")],
        "reglas": [[titulo.replace("{limite}", str(limite)), texto] for titulo, texto in tx.REGLAS],
    }


DIAS_LARGOS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES_LARGOS = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
                "septiembre", "octubre", "noviembre", "diciembre"]


def _mayus(s):
    return s[0].upper() + s[1:]


def comida_del_dia(k, M, hoy, ctx):
    """Qué comer un día (comidaDelDia de nutricion.js). None si está fuera del plan. ctx: ver nut_dia."""
    nd = nut_dia(k, M.get(k), *ctx)
    if not nd:
        return None
    p = nd.get("personalizado")
    if p:
        return {"tipo": f"Día {nd['name'].lower()} · menú personalizado", "col": nd["col"],
                "kp": [[f"{nd['kcal']} kcal", "Calorías"], [nd["hc"], "Carbohidratos"],
                       [f"~{p['proteina']} g", "Proteína"], [f"~{p['grasa']} g", "Grasa"]],
                "menu": p["menu"], "sinDeficit": None,
                "aviso": "Menú personalizado. Calorías y macronutrientes orientativos; no añadir automáticamente las 300 kcal del menú genérico."}
    return {"tipo": f"Día {nd['name'].lower()}", "col": nd["col"],
            "kp": [[f"{nd['kcal']} kcal", "Calorías"], [nd["hc"], "Carbohidratos"], ["~140 g", "Proteína"], ["~65 g", "Grasa"]],
            "menu": tx.MENUS[nd["type"]][1],
            "sinDeficit": (f"{'Hoy sin' if k == hoy else 'Sin'} déficit ({nd['why']}). {tx.SIN_DEFICIT}") if nd["why"] else None,
            "aviso": tx.AVISO_COMIDA}


def calendario_nutricion(today, M, hoy, ctx):
    """Calendario de comidas (calendarioNutricion de nutricion.js). None si no hay días con dieta."""
    claves = sorted(k for k in M if nut_dia(k, M[k], *ctx))
    if not claves:
        return None
    meses, dias = [], {}
    fin = claves[-1][:7]
    d = _fecha(claves[0][:7] + "-01")
    while _iso(d)[:7] <= fin:
        mes = _iso(d)[:7]
        celdas = [None] * d.weekday()
        titulo = _mayus(MESES_LARGOS[d.month - 1]) + " " + str(d.year)
        while _iso(d)[:7] == mes:
            k = _iso(d)
            nd = nut_dia(k, M.get(k), *ctx)
            largo = f"{DIAS_LARGOS[d.weekday()]}, {d.day} de {MESES_LARGOS[d.month - 1]}"
            celdas.append({"fecha": k, "dia": d.day, "col": nd["col"] if nd else None,
                           "tipo": nd["name"] if nd else None,
                           "etiqueta": f"{largo}: {('día ' + nd['name'].lower()) if nd else 'fuera del plan'}"})
            if nd:
                dias[k] = {"titulo": _mayus(largo), "sesion": M[k]["label"], "comida": comida_del_dia(k, M, hoy, ctx)}
            d += timedelta(days=1)
        while len(celdas) % 7:
            celdas.append(None)
        meses.append({"mes": mes, "titulo": titulo,
                      "semanas": [celdas[i:i + 7] for i in range(0, len(celdas), 7)]})
    inicial = today if today in dias else (next((k for k in claves if k > today), None) or claves[-1])
    return {"meses": meses, "dias": dias, "inicial": inicial,
            "leyenda": [[NUT[t][1], NUT[t][0]] for t in ("hard", "mid", "easy")]}
