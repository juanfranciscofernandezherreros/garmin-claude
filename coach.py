"""Entrenador personal: analiza actividades, recuperación y plan y genera el resumen de la pestaña «Resumen».

Se ejecuta en cada build_dashboard.py, así que los consejos se actualizan con la sincronización diaria.
Devuelve solo datos (textos ya redactados); el HTML lo pinta renderRs() en el dashboard.
"""
from datetime import date, datetime, timedelta

RUN_TYPES = ("running", "track_running", "trail_running", "treadmill_running", "street_running")
STRENGTH_TYPES = ("strength_training", "hiit", "pilates", "yoga", "indoor_cardio")
# El objetivo de la media y la meta de peso vienen del plan (textos.objetivo, spec 0063)
DIAS_SEMANA = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")
PREFIJOS = ("Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom")


def _is_run(t):
    return t in RUN_TYPES or "running" in t


def _d(s):
    return date.fromisoformat(s[:10])


def _fmt_t(s):
    s = int(round(s))
    h, m, sec = s // 3600, s % 3600 // 60, s % 60
    return f"{h}:{m:02d}:{sec:02d}" if h else f"{m}:{sec:02d}"


def _pace(mps):
    if not mps or mps <= 0.5:
        return "–"
    s = round(1000 / mps)
    return f"{s // 60}:{s % 60:02d} /km"


def _avg(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def _n(x, d=1):
    """Número con d decimales y coma, para los textos del Resumen (spec 0009)."""
    return f"{x:.{d}f}".replace(".", ",")


def _km(x):
    return f"{x:.0f}" if x >= 10 else f"{_n(x)}"


def _race_km(label):
    try:
        return float(label.upper().replace("K", "").replace(",", "."))
    except ValueError:
        return None


def _fecha_larga(w, plan):
    """El día de la tirada larga de una semana: el que marque «dias» como larga o, si no hay, el sábado."""
    lunes = _d(w["lunes"])
    for i in range(7):
        d = lunes + timedelta(days=i)
        if (plan.get("dias") or {}).get(d.isoformat(), {}).get("t") == "l":
            return d
    return lunes + timedelta(days=5)


def _sesion_clave(w, plan):
    """(día de la semana 0–6 o None, texto) de la sesión clave: el día es el que tiene en el calendario (spec 0063)."""
    texto = w["clave"]
    prefijo = next((i for i, p in enumerate(PREFIJOS) if texto.startswith(p + ": ")), None)
    if prefijo is not None:
        texto = texto[len(PREFIJOS[prefijo]) + 2:]
    lunes = _d(w["lunes"])
    calidad = [i for i in range(7)
               if (plan.get("dias") or {}).get((lunes + timedelta(days=i)).isoformat(), {}).get("t") == "q"]
    if calidad:
        return (prefijo if prefijo in calidad else calidad[0]), texto
    return prefijo, texto


def coach(rows, det, plan, today=None, lthr=None):
    today = today or date.today()
    runs = [r for r in rows if _is_run(r["type"]) and (r.get("distance") or 0) > 500]

    def within(lst, days):
        a = today - timedelta(days=days - 1)
        return [r for r in lst if a <= _d(r["startTimeLocal"]) <= today]

    good, watch, info = [], [], []
    objetivo = plan["textos"]["objetivo"]
    meta_peso = float(objetivo["peso_kg"])
    limite_peso = -int(-meta_peso // 1)

    # ---------------- semana del plan ----------------
    weeks = plan.get("weeks", [])
    # Referencia del plan (spec 0056): el domingo sin carrera ni tirada larga ya se mira la semana siguiente
    domingo_libre = (today.weekday() == 6 and not any(_d(r["fecha"]) == today for r in plan.get("races", []))
                     and (plan.get("dias") or {}).get(today.isoformat(), {}).get("t") != "l")
    desde = today + timedelta(days=1) if domingo_libre else today
    cur = next((w for w in weeks if _d(w["lunes"]) <= desde < _d(w["lunes"]) + timedelta(days=7)), None)
    nxt4 = [w for w in weeks if _d(w["lunes"]) >= (_d(cur["lunes"]) if cur else desde)][:4]
    plan4 = _avg([w["km"] for w in nxt4]) or 0
    next_long = next((w for w in weeks if w["larga"] > 0 and _fecha_larga(w, plan) >= desde), None)

    # ---------------- volumen y constancia ----------------
    wk_start = today - timedelta(days=today.weekday())
    km_week = sum(r["distance"] for r in runs if _d(r["startTimeLocal"]) >= wk_start) / 1000
    km28 = sum(r["distance"] for r in within(runs, 28)) / 1000
    avg4 = km28 / 4
    km_prev = sum(r["distance"] for r in runs if today - timedelta(days=83) <= _d(r["startTimeLocal"]) < today - timedelta(days=27)) / 1000 / 8
    n14 = len(within(runs, 14))
    strength14 = len([r for r in within(rows, 14) if r["type"] in STRENGTH_TYPES])
    last_run = runs[0] if runs else None
    days_since = (today - _d(last_run["startTimeLocal"])).days if last_run else None

    if plan4 and avg4 < plan4 * 0.7:
        watch.append(["📉", "Volumen por debajo del plan",
                      f"Media de {_km(avg4)} km/semana en las últimas 4 semanas"
                      + (f" (antes rondabas {_km(km_prev)})" if km_prev > avg4 * 1.3 else "")
                      + f". El plan pide ~{_km(plan4)} km/semana el próximo mes: súbelo poco a poco, "
                        "sin pasar de un 10–15 % más cada semana."])
    elif plan4 and avg4 < plan4 * 0.9:
        info.append(["📈", "Volumen algo por debajo del plan",
                     f"{_km(avg4)} km/semana de media en 4 semanas, frente a ~{_km(plan4)} km previstos. "
                     "Vas bien encaminado: suma un rodaje suave corto si te ves con fuerzas."])
    elif plan4:
        good.append(["📈", "Volumen en línea con el plan",
                     f"{_km(avg4)} km/semana de media en 4 semanas, frente a ~{_km(plan4)} km previstos."])

    if n14 >= 5:
        good.append(["📅", "Constancia", f"{n14} salidas a correr en las últimas 2 semanas."])
    elif n14 <= 3:
        watch.append(["📅", "Pocas salidas a correr",
                      f"Solo {n14} en 2 semanas. Para la media necesitas 3–4 por semana, aunque alguna sea corta."])

    if strength14 >= 2:
        good.append(["🏋️", "Fuerza y movilidad",
                     f"{strength14} sesiones de fuerza, HIIT, pilates o yoga en 2 semanas. Protegen rodillas y gemelos."])
    elif strength14 == 0:
        watch.append(["🏋️", "Sin fuerza en 2 semanas",
                      "Mete 2 sesiones cortas (20–30 min): sentadilla, zancadas, gemelos y core."])

    # ---------------- tirada larga ----------------
    long21 = max((r["distance"] / 1000 for r in within(runs, 21)), default=0)
    if next_long:
        L = next_long["larga"]
        if long21 < L - 3:
            watch.append(["🛣️", "Tirada larga corta",
                          f"Lo más largo en 3 semanas: {_km(long21)} km. La próxima larga del plan es de {str(L).replace('.', ',')} km "
                          f"(semana del {_d(next_long["lunes"]).strftime('%d/%m')}). Haz ese salto a ritmo muy cómodo."])
        else:
            good.append(["🛣️", "Tiradas largas", f"Has hecho {_km(long21)} km seguidos; la próxima larga del plan es de {L} km."])

    # ---------------- intensidad (zonas de FC) ----------------
    zs, ztot = [0] * 5, 0
    for r in within(runs, 28):
        for z in (det.get(r["activityId"]) or {}).get("zones") or []:
            if 1 <= z[0] <= 5:
                zs[z[0] - 1] += z[1]
                ztot += z[1]
    easy = (zs[0] + zs[1]) / ztot if ztot else None
    if ztot > 3 * 3600 and easy is not None:
        hard = (zs[3] + zs[4]) / ztot
        if easy < 0.6:
            watch.append(["❤️", "Demasiado tiempo a intensidad media-alta",
                          f"Solo el {easy:.0%} del tiempo corriendo en Z1–Z2 en 4 semanas (Z4–Z5: {hard:.0%}). "
                          "Para la media, ~75–80 % debería ser suave: rodajes a ritmo de poder hablar, "
                          "aunque te parezcan lentos. Así las series salen mejor."])
        else:
            good.append(["❤️", "Buen reparto de intensidad", f"{easy:.0%} del tiempo en Z1–Z2 en las últimas 4 semanas."])

    # ---------------- recuperación ----------------
    H = [h for h in plan.get("health", []) if _d(h["fecha"]) <= today]
    H14 = [h for h in H if _d(h["fecha"]) > today - timedelta(days=14)]
    sl = [h["sueno_h"] for h in H14 if h["sueno_h"]]
    no_watch = len([h for h in H14 if not h["sueno_h"]])
    if sl:
        s_avg, short = sum(sl) / len(sl), len([x for x in sl if x < 6])
        sc = _avg([h["sueno_pts"] for h in H14])
        txt = (f"{_n(s_avg)} h de media en 2 semanas" + (f" (puntuación {sc:.0f}/100)" if sc else "")
               + (f", {short} noches por debajo de 6 h" if short else ""))
        if s_avg < 6.5:
            watch.append(["😴", "Duermes poco",
                          txt + ". Es lo que más frena tu recuperación y tu pérdida de peso: apunta a 7–7,5 h, "
                                "sobre todo la noche después de series o tiradas largas."])
        else:
            good.append(["😴", "Sueño suficiente", txt + "."])
        if no_watch >= 3:
            info.append(["⌚", "Noches sin datos", f"{no_watch} de las últimas 14 noches sin registro de sueño. "
                                                  "Duerme con el reloj para que la valoración diaria sea fiable."])

    hv = next((h for h in reversed(H) if h["vfc_estado"]), None)
    if hv:
        if hv["vfc_estado"] == "BALANCED":
            good.append(["💓", "VFC equilibrada", f"Media semanal {hv["vfc_7d"]} ms, dentro de tu rango ({hv["vfc_baja"]}–{hv["vfc_alta"]} ms). Asimilas bien la carga."])
        else:
            watch.append(["💓", "VFC fuera de tu rango", f"Estado «{hv["vfc_estado"].lower()}» (media semanal {hv["vfc_7d"]} ms). "
                                                       "Prioriza sueño y rodajes suaves hasta que vuelva a equilibrada."])
    rhr7 = _avg([h["fc_reposo"] for h in H[-7:]])
    rhr28 = _avg([h["fc_reposo"] for h in H[-35:-7]])
    if rhr7 and rhr28:
        if rhr7 >= rhr28 + 3:
            watch.append(["🫀", "Pulso en reposo al alza", f"{rhr7:.0f} ppm esta semana vs {rhr28:.0f} antes: posible fatiga, estrés o algo de catarro."])
        else:
            good.append(["🫀", "Pulso en reposo estable", f"{rhr7:.0f} ppm de media esta semana ({rhr28:.0f} el mes anterior)."])

    # ---------------- forma: VO2 y predicciones ----------------
    vo2 = plan.get("vo2") or []
    if len(vo2) >= 2:
        ref = next((v for v in reversed(vo2) if _d(v["fecha"]) <= today - timedelta(days=56)), vo2[0])
        d = vo2[-1]["valor"] - ref["valor"]
        (good if d >= -0.5 else watch).append(
            ["🫁", "VO2 máx", f"{_n(vo2[-1]['valor'])} ({'+' if d >= 0 else '−'}{_n(abs(d))} en 8 semanas)."
             + ("" if d >= -0.5 else " Normal si has bajado volumen; vuelve a subir con la base.")])
    pred = [p for p in (plan.get("pred") or []) if p["media"]]
    half = None
    if pred:
        half = pred[-1]["media"]
        # «hace 3 meses» = 90 días, igual que Forma (ago(P, 90) en ui/forma.js; spec 0070)
        ref = next((p for p in reversed(pred) if _d(p["fecha"]) <= today - timedelta(days=90)), pred[0])
        d = ref["media"] - half
        txt = f"Garmin te da {_fmt_t(half)} en la media ({_pace(21097.5 / half)})"
        if d > 30:
            txt += f", {_fmt_t(d)} mejor que hace 3 meses"
        txt += f". Garmin suele ser optimista: el objetivo del plan es {objetivo['media']}."
        good.append(["🎯", "Predicción de media maratón", txt])

    # ---------------- última carrera ----------------
    race_note = None
    for race in reversed(plan.get("races", [])):
        rd, name, dist = race["fecha"], race["nombre"], race["distancia"]
        rdd = _d(rd)
        if not (today - timedelta(days=10) <= rdd <= today):
            continue
        km = _race_km(dist)
        act = next((r for r in runs if _d(r["startTimeLocal"]) == rdd and (not km or r["distance"] >= km * 900)), None)
        if not act:
            break
        t = act["duration"]
        before = [p for p in (plan.get("pred") or []) if _d(p["fecha"]) < rdd and p["t10k"]]
        txt = f"{_fmt_t(t)} en {_n(act['distance'] / 1000, 2)} km ({_pace(act.get('averageSpeed'))})"
        if km and abs(km - 10) < 0.6 and before:
            p10 = before[-1]["t10k"] * act["distance"] / 10000
            dd = t - p10
            txt += (f", {_fmt_t(-dd)} mejor que lo que predecía Garmin ({_fmt_t(before[-1]['t10k'])})" if dd < 0
                    else f", {_fmt_t(dd)} por encima de la predicción de Garmin ({_fmt_t(before[-1]['t10k'])}), que suele ser optimista")
        best10 = [r for r in runs if r is not act and 9500 <= r["distance"] <= 10600]
        if best10 and abs((km or 0) - 10) < 0.6:
            pb = min(best10, key=lambda r: r["duration"] * 10000 / r["distance"])
            if t * 10000 / act["distance"] < pb["duration"] * 10000 / pb["distance"]:
                txt += ". Es tu 10K más rápido registrado"
        good.insert(0, ["🏁", name, txt + "."])
        race_note = (name, rdd, act)
        if lthr and act.get("averageHR") and act["averageHR"] < lthr * 0.85 and (km or 0) >= 5:
            info.append(["⌚", "Pulso de la carrera sospechoso",
                         f"FC media de {act['averageHR']:.0f} ppm en {name}, muy baja para ir a tope "
                         f"(tu umbral está en {lthr} ppm). Probablemente el sensor de muñeca leyó mal: "
                         "ajusta la correa o usa banda de pecho en las carreras."])
        break

    # ---------------- peso ----------------
    ws = (plan.get("weight") or {}).get("series") or []
    if ws:
        w = ws[-1]["kg"]
        old = next((x for x in reversed(ws) if _d(x["fecha"]) <= _d(ws[-1]["fecha"]) - timedelta(days=21)), None)
        trend = ""
        if old and abs(old["kg"] - w) >= 0.2:
            gap = (_d(ws[-1]["fecha"]) - _d(old["fecha"])).days
            when = f"en {round(gap / 7)} semanas" if gap <= 49 else f"desde el {_d(old['fecha']).strftime('%d/%m')}"
            trend = f" ({'−' if old['kg'] > w else '+'}{_n(abs(w - old['kg']))} kg {when})"
        if w >= limite_peso:
            info.append(["⚖️", "Peso", f"{_n(w)} kg{trend}. Objetivo < {limite_peso} kg: faltan {_n(w - meta_peso)} kg (hasta {_n(meta_peso)}). "
                                      "Déficit moderado los días suaves y comer bien los días de series y tirada larga."])
        else:
            good.append(["⚖️", "Peso objetivo alcanzado", f"{_n(w)} kg{trend}. Ahora toca mantener."])

    # ---------------- próxima carrera ----------------
    nx = next((r for r in plan.get("races", []) if _d(r["fecha"]) > today), None)
    nx_days = (_d(nx["fecha"]) - today).days if nx else None

    # ---------------- prioridades de la semana ----------------
    actions = []
    if cur:
        n, start, phase, km, larga, key, extra, race = (cur[k] for k in ("n", "lunes", "fase", "km", "larga", "clave", "cuestas", "carrera"))
        dt = plan.get("detail", {}).get(n) or []
        series = next((x[1] for x in dt if x[0] == "Series"), "")
        ritmos = next((x[1] for x in dt if x[0] == "Ritmos"), "")
        # solo lo que queda desde el día de referencia (spec 0056)
        dia, texto = _sesion_clave(cur, plan)
        if dia is None or _d(start) + timedelta(days=dia) >= desde:
            titulo = "Sesión clave de la semana" if dia is None else f"Sesión clave del {DIAS_SEMANA[dia]}"
            # el detalle de «detalle» es el de la sesión del miércoles
            pasos = series if dia == 2 else ""
            actions.append(["⚡", titulo, (pasos or texto) + (f". Ritmos: {ritmos}" if ritmos and dia == 2 else "")])
        if larga and _fecha_larga(cur, plan) >= desde:
            actions.append(["🛣️", "Tirada larga", f"{larga} km a ritmo cómodo (deberías poder hablar). Es la sesión más importante para la media."])
        if race:
            actions.append(["🏁", "Carrera", race])
        if extra:
            actions.append(["⛰️", "Cuestas / fuerza", extra])
    top = [w for w in watch if w[0] in ("😴", "❤️", "📉")]
    for w in top[:2]:
        tip = {"😴": "Esta semana: acuéstate 30 min antes al menos 4 noches.",
               "❤️": "Los rodajes de esta semana, en Z2: si el pulso pasa de Z2, camina 30 s.",
               "📉": f"No recuperes el volumen de golpe: esta semana {_km(min(plan4, avg4 * 1.15 + 2))} km es suficiente."}[w[0]]
        actions.append([w[0], w[1], tip])

    # ---------------- veredicto y mensaje ----------------
    nw = len(watch)
    level = 0 if nw <= 1 else 1 if nw <= 3 else 2
    verdict = [["#16a34a", "En buen camino"], ["#d97706", "Bien, con cosas que ajustar"], ["#dc2626", "Toca reajustar"]][level]

    msg = []
    if race_note:
        name, rdd, act = race_note
        ago = (today - rdd).days
        cuando = "Hoy" if ago == 0 else "Ayer" if ago == 1 else f"Hace {ago} días"
        msg.append(f"{cuando} corriste {name} en {_fmt_t(act['duration'])} ({_pace(act.get('averageSpeed'))}). Buen trabajo.")
    if cur:
        n, start, phase, km, larga, key, extra, race = (cur[k] for k in ("n", "lunes", "fase", "km", "larga", "clave", "cuestas", "carrera"))
        quien = "La semana que viene es la" if _d(start) > today else "Estás en la"
        msg.append(f"{quien} semana {n} del plan, fase de {phase.lower()}: {str(km).replace('.', ',')} km"
                   + (f" con tirada larga de {larga} km" if larga else "") + ".")
        if phase == "Recuperación":
            dia = _sesion_clave(cur, plan)[0]
            miercoles = (f" y la sesión del {DIAS_SEMANA[dia]} controlada"
                         if dia is not None and _d(start) + timedelta(days=dia) >= desde else "")
            msg.append(f"Ahora lo que toca es recuperar: rodajes suaves de verdad{miercoles}. "
                       "La forma que ganaste no se pierde por una semana tranquila.")
        elif phase in ("Base", "Específica"):
            msg.append("Es momento de construir: constancia por encima de heroicidades.")
        elif phase in ("Puesta a punto", "Afinado", "Carrera", "Descarga"):
            msg.append("Menos volumen y la misma chispa: llega a la carrera con ganas, no cansado.")
    focus = {"❤️": "hacer los rodajes suaves de verdad, en Z2", "😴": "dormir más", "📉": "recuperar el volumen poco a poco",
             "🛣️": "alargar la tirada larga", "📅": "salir a correr más a menudo", "🏋️": "volver a la fuerza",
             "💓": "descansar hasta que la VFC se equilibre", "🫀": "vigilar la fatiga", "🫁": "reconstruir la base aeróbica"}
    if watch:
        f = [focus[w[0]] for w in watch[:2] if w[0] in focus]
        msg.append("Lo que más te va a hacer mejorar ahora: " + " y ".join(f) + ".")
    if nx:
        msg.append(f"Próximo objetivo: {nx['nombre']} en {nx_days} días.")

    # Volumen semanal: 8 semanas reales + 4 del plan [lunes, km reales, km plan]
    pw = {w["lunes"]: w["km"] for w in weeks}
    vol = []
    for i in range(-7, 5):
        m = wk_start + timedelta(days=7 * i)
        real = sum(r["distance"] for r in runs if m <= _d(r["startTimeLocal"]) < m + timedelta(days=7)) / 1000 if i <= 0 else None
        vol.append([m.isoformat(), None if real is None else round(real, 1), pw.get(m.isoformat())])

    return {
        "vol": vol,
        "date": today.isoformat(),
        "verdict": verdict,
        "msg": " ".join(msg),
        "msg_partes": msg,  # las mismas frases por separado: el Resumen las pinta como lista (spec 0030)
        "good": good, "watch": watch, "info": info, "actions": actions,
        "kpi": [
            [f"{_km(km_week)} km", "Esta semana" + (f" · plan {str(cur['km']).replace('.', ',')} km" if cur else "")],
            [f"{_km(avg4)} km", "Media semanal (4 sem.)"],
            [f"{n14}", "Salidas a correr (14 días)"],
            [f"{_km(long21)} km", "Más larga (21 días)"],
            [f"{easy:.0%}" if easy is not None else "–", "Tiempo suave Z1–Z2 (28 días)"],
            [_fmt_t(half) if half else "–", "Predicción media"],
        ],
        "days_since_run": days_since,
    }
