"""Agenda (spec 0089, T015). Traslado de ui/agenda.js: valoración de cada día y datos de días, semanas y actividades.

Sin cambios de lógica ni de textos. Solo stdlib. Recibe el plan del día (dia_plan), las actividades, la salud y
la fecha de hoy como argumentos. Equivalencia probada con casos_agenda.json.
"""
import re
from datetime import date, timedelta

from app.domain.calculations.actividad import run_js
from app.domain.calculations.formato_es import (DIAS_CORTOS, DIAS_LARGOS, MESES_LARGOS, fH, fN, fP, fT, numero_es)
from app.domain.calculations.plan_diario import _redondeo_js
from app.domain.calculations.tipos_actividad import ti

HRVS = {"BALANCED": "equilibrada", "UNBALANCED": "desequilibrada", "LOW": "baja", "POOR": "muy baja"}


def _gt(v, limite):
    return v is not None and v > limite


def _ge(v, limite):
    return v is not None and v >= limite


def _texto(v):
    """Un número como lo concatena JavaScript («10», no «10.0»)."""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def _lc(s):
    """lc() de formato.js: minúscula en la primera letra si empieza con mayúscula."""
    return s[0].lower() + s[1:] if re.match(r"^[A-ZÁÉÍÓÚ][a-záéíóúñ]", s) else s


def _iso(d):
    return d.isoformat()


def _sumar_dias(fecha, n):
    return _iso(date.fromisoformat(fecha[:10]) + timedelta(days=n))


def ag_verdict(k, p, a, h, today, M, D, extra=None):
    """Valoración de un día: texto corto (v), color (c) y explicación (txt). p: sesión del plan; a: actividades;
    extra: {fecha: [títulos publicados]} (spec 0099), para anunciar lo de mañana entero."""
    runs = [r for r in a if run_js(r["type"])]
    other = [r for r in a if not run_js(r["type"])]
    km = sum(r["distance"] / 1000 for r in runs)
    run_plan = bool(p) and p["t"] in ("q", "e", "l", "r")
    rest_plan = not p or p["t"] in ("rest", "x")
    if k > today:
        v, c = "Próximo", "#94a3b8"
    elif k == today and not a:
        v, c = "Pendiente", "#94a3b8"
    elif run_plan:
        if runs:
            q = km / p["km"] if p.get("km") else 1
            if not p.get("km") or 0.85 <= q <= 1.2:
                v, c = "Cumplido", "var(--ok)"
            elif q < 0.85:
                v, c = f"Más corto ({fN(km, 1)} de {_texto(p['km'])} km)", "var(--warn)"
            else:
                v, c = f"Más largo ({fN(km, 1)} de {_texto(p['km'])} km)", "var(--warn)"
        elif a:
            v, c = "Cambiado por " + ti(other[0]["type"])[0].lower(), "var(--warn)"
        else:
            v, c = "No hecho", "var(--bad)"
    elif not p:
        v, c = ("Hecho", "var(--ok)") if a else ("Sin plan", "var(--neutral)")
    elif rest_plan:
        if a:
            v, c = (("Actividad libre hecha", "var(--ok)") if p["t"] == "x"
                    else ("Extra en día de descanso", "var(--warn)"))
        else:
            v, c = "Descanso", "#94a3b8"
    else:
        if other:
            v, c = "Cumplido", "var(--ok)"
        elif runs:
            v, c = "Cambiado por carrera", "var(--warn)"
        else:
            v, c = "No hecho", "var(--bad)"
    if k > today:
        return {"v": v, "c": c, "txt": ""}

    # Intensidad frente a lo que pide la sesión: límites de FC escritos en el plan («< 130», «por debajo de ~150»)
    lim = []
    for s in ([[p["label"], ""]] + list(p.get("st") or []) if p else []):
        t = s[0] + " " + s[1]
        m = re.search(r"(?:<|por debajo de ~?)\s*(\d{3})", t)
        if m:
            lim.append([int(m.group(1)), "bike" if re.search(r"spinning|cycling|bici", t, re.I)
                        else "run" if re.search(r"rodaje|carrera|\bkm\b", t, re.I) else ""])
    if p and p["t"] in ("e", "l") and not lim:
        lim.append([150, "run"])

    def bike(r):
        return bool(re.search(r"cycling|spinning", r["type"]))

    soft = bool(p) and (p["t"] in ("e", "l", "px", "x", "rest", "bk") or bool(re.search(r"suave|regenerativ|recuperaci", p["label"], re.I)))
    hard = []
    for r in a:
        nm = ti(r["type"])[0].lower()
        L = next((l for l in lim if not l[1] or (bike(r) if l[1] == "bike" else run_js(r["type"]))), None)
        if L and _gt(r.get("averageHR"), L[0] + 3):
            hard.append(f"{nm} con FC media {_texto(_redondeo_js(r['averageHR']))}, por encima del límite de {L[0]} que pedía el plan")
        elif soft and _ge(r.get("aerobicTrainingEffect"), 3.5):
            hard.append(f"{nm} con TE {fN(r['aerobicTrainingEffect'], 1)}, más de lo que pedía un día suave")
    if hard and c == "var(--ok)":
        v, c = "Hecho, más intenso", "var(--warn)"

    T = []
    max_te = max([0] + [r.get("aerobicTrainingEffect") or 0 for r in a])
    # Qué hiciste y si encaja con el plan
    if a:
        partes = []
        for r in a:
            dist = (fN(r["distance"] / 1000, 1) + " km, ") if _gt(r.get("distance"), 500) else ""
            fc = (", FC " + _texto(_redondeo_js(r["averageHR"]))) if r.get("averageHR") else ""
            partes.append(f"{ti(r['type'])[0].lower()} ({dist}{fT(r.get('duration'))}{fc})")
        T.append("Hiciste " + " y ".join(partes) + ".")
        if hard:
            T.append("Ojo: " + "; ".join(hard) + ".")
        elif p and p["t"] == "r" and runs:
            T.append("Carrera completada.")
        elif p and p["t"] == "q" and runs:
            T.append("Buena sesión de calidad: le diste el estímulo que buscaba." if max_te >= 3
                     else "Sesión de calidad algo floja de estímulo (TE por debajo de 3).")
        elif c == "var(--ok)" and p:
            T.append("La intensidad encaja con lo que pedía el plan.")
        elif c == "var(--warn)" and p and not rest_plan and v != "Cumplido":
            T.append(f"El plan era «{p['label']}».")
    elif k == today:
        T.append(f"Hoy toca {_lc(p['label'])}{' (' + _texto(p['km']) + ' km)' if p.get('km') else ''}." if p
                 else "Hoy no hay nada planificado.")
    elif p and not rest_plan:
        T.append(f"No registraste la sesión prevista («{p['label']}»). No hace falta recuperarla: sigue el plan.")

    # Cómo llegaste de recuperación
    h = h or {}
    bad = bool(h) and ((h.get("sueno_pts") is not None and h["sueno_pts"] < 60)
                       or (h.get("bb_despertar") is not None and h["bb_despertar"] < 35)
                       or h.get("vfc_estado") in ("LOW", "POOR"))
    if h and (h.get("sueno_h") is not None or h.get("bb_despertar") is not None):
        partes = [
            (f"dormiste {fH(h['sueno_h'])}" + (f" ({_texto(h['sueno_pts'])} pts)" if h.get("sueno_pts") is not None else ""))
            if h.get("sueno_h") is not None else "",
            ("VFC " + (HRVS.get(h["vfc_estado"]) or h["vfc_estado"].lower())) if h.get("vfc_estado") else "",
            (f"Body Battery {_texto(h['bb_despertar'])} al despertar") if h.get("bb_despertar") is not None else "",
        ]
        txt = ", ".join(x for x in partes if x)
        good = _ge(h.get("sueno_pts"), 75) and _ge(h.get("bb_despertar"), 70) and not bad
        if bad:
            cola = ": recuperación justa" + (", baja un punto la intensidad hoy." if k == today else ".")
        else:
            cola = ": llegaste bien recuperado." if good else "."
        T.append(txt[:1].upper() + txt[1:] + cola)

    # Consejo para el día siguiente (solo ayer y hoy)
    nk = _sumar_dias(k, 1)
    N = M.get(nk)
    yd = _sumar_dias(today, -1)
    hoy_hecho = nk == today and any(r["startTimeLocal"][:10] == today for r in D)
    mas = (extra or {}).get(nk) or []
    if not N and mas:
        N = {"t": "q", "label": mas[0]}
        mas = mas[1:]
    elif mas and N["t"] in ("rest", "x"):
        N, mas = {"t": "q", "label": mas[0]}, mas[1:]
    if N and k >= yd and not hoy_hecho:
        lb = " y ".join([_lc(N["label"])] + [_lc(x) for x in mas])
        pre = "Hoy toca" if nk == today else "Mañana toca"
        loaded = bool(hard) or max_te >= 3.5 or bad
        if loaded:
            if N["t"] in ("q", "l", "r"):
                cola = ": llega con las piernas frescas, el resto del día suave y prioriza dormir."
            elif N["t"] in ("hx", "gym", "end", "str"):
                cola = ": mantén la clase moderada y sin cargar piernas."
            else:
                cola = ": buen día para recuperar."
        else:
            cola = ": aprovecha para descansar." if N["t"] == "rest" else "."
        T.append(f"{pre} {lb}{' (' + _texto(N['km']) + ' km)' if N.get('km') else ''}" + cola)
    return {"v": v, "c": c, "txt": " ".join(T)}


def valorar_varias(R, titulos, hechas, previstas, k, today, descanso):
    """La valoración de un día con sesiones publicadas (spec 0099): cuenta sesiones y no atribuye una actividad a una
    sesión cuando no se sabe. descanso: la previsión base no es un entrenamiento."""
    if k > today or not previstas or (previstas == 1 and not descanso):
        return R
    if hechas >= previstas:
        v, c = ("Cumplido" if previstas == 1 else f"Cumplido ({previstas} sesiones)"), "var(--ok)"
    elif hechas:
        v, c = f"{hechas} de {previstas} sesiones", "var(--warn)"
    elif k == today:
        v, c = "Pendiente", "#94a3b8"
    else:
        v, c = "No hecho", "var(--bad)"
    return {"v": v, "c": c, "txt": "Previsto: " + " y ".join(f"«{t}»" for t in titulos) + "."}


def agenda_datos(n, hoy, D, health, stats, M, extra=None):
    """Días desde hoy hacia atrás (n como máximo) con su plan, actividades, salud y valoración."""
    H = {}
    for r in health or []:
        H[r["fecha"]] = r
    S = {}
    for r in stats or []:
        S[r["fecha"]] = r
    A = {}
    for r in D:
        A.setdefault(r["startTimeLocal"][:10], []).append(r)
    for a in A.values():
        a.sort(key=lambda r: r["startTimeLocal"])
    primera = sorted(list(H.keys()) + list(A.keys()))
    first = primera[0] if primera else hoy
    ks = []
    for i in range(n):
        k = _sumar_dias(hoy, -i)
        if k < first:
            break
        ks.append(k)
    fut = [k for k in (_sumar_dias(hoy, 1), _sumar_dias(hoy, 2)) if M.get(k) or (extra or {}).get(k)]
    dias = []
    for k in ks:
        p, a = M.get(k), A.get(k, [])
        dias.append({"k": k, "p": p, "a": a, "h": H.get(k), "s": S.get(k),
                     "R": ag_verdict(k, p, a, H.get(k), hoy, M, D, extra)})
    return {"today": hoy, "first": first, "ks": ks, "fut": fut, "dias": dias,
            "mas": bool(ks) and ks[-1] > first}


def km_carrera_por_dia(D):
    """{día: [km de cada carrera]} en el orden de D. Se calcula una vez: agenda_semana ya no recorre todas las
    actividades por cada día de cada semana (spec 0096, P1)."""
    por_dia = {}
    for r in D:
        if run_js(r["type"]):
            por_dia.setdefault(r["startTimeLocal"][:10], []).append(r["distance"] / 1000)
    return por_dia


def agenda_semana(w, M, D, semanas, por_dia=None):
    """Km de carrera hechos y previstos de la semana que empieza el lunes w."""
    pw = next((x["km"] for x in semanas if x["lunes"] == w), None)
    if pw is None:
        pw = 0
        for i in range(7):
            p = M.get(_sumar_dias(w, i))
            pw += (p.get("km") or 0) if p else 0
    if por_dia is None:
        por_dia = km_carrera_por_dia(D)
    ak = 0
    for i in range(7):
        for km in por_dia.get(_sumar_dias(w, i), ()):  # mismo orden de suma que antes: el mismo resultado
            ak += km
    return [ak, pw]


def dia_largo(k):
    """Fecha larga con mayúscula: «Martes, 24 de noviembre»."""
    d = date.fromisoformat(k)
    s = f"{DIAS_LARGOS[d.weekday()]}, {d.day} de {MESES_LARGOS[d.month - 1]}"
    return s[0].upper() + s[1:]


def dia_corto(k):
    """Fecha corta con mayúscula para «Próximos días»: «Jue 26»."""
    d = date.fromisoformat(k)
    s = f"{DIAS_CORTOS[d.weekday()]} {d.day}"
    return s[0].upper() + s[1:]


def linea_actividad(r):
    """Línea de una actividad en la Agenda: icono, nombre, km, tiempo, ritmo, FC y TE."""
    s = f"{ti(r['type'])[1]} {r.get('activityName') or ti(r['type'])[0]} · "
    s += (fN(r["distance"] / 1000, 2) + " km · ") if _gt(r.get("distance"), 0) else ""
    s += fT(r.get("duration"))
    s += (" · " + fP(r.get("averageSpeed")) + " /km") if run_js(r["type"]) else ""
    s += (" · FC " + _texto(_redondeo_js(r["averageHR"]))) if r.get("averageHR") else ""
    s += (" · TE " + fN(r["aerobicTrainingEffect"], 1)) if r.get("aerobicTrainingEffect") else ""
    return s


def salud_dia(hh, s):
    """Salud del día en la Agenda: [antes, en negrita, después] de cada dato que haya."""
    out = []
    if hh and hh.get("sueno_h") is not None:
        out.append(["Sueño ", fH(hh["sueno_h"]), (" · " + _texto(hh["sueno_pts"]) + " pts") if hh.get("sueno_pts") is not None else ""])
    if hh and hh.get("vfc") is not None:
        out.append(["VFC ", _texto(hh["vfc"]) + " ms",
                    (" · " + (HRVS.get(hh["vfc_estado"]) or hh["vfc_estado"].lower())) if hh.get("vfc_estado") else ""])
    if hh and hh.get("fc_reposo") is not None:
        out.append(["FC reposo ", _texto(hh["fc_reposo"]), ""])
    if hh and hh.get("bb_despertar") is not None:
        out.append(["Body Battery ", _texto(hh["bb_despertar"]), " al despertar"])
    if hh and hh.get("estres") is not None:
        out.append(["Estrés ", _texto(hh["estres"]), ""])
    if s:
        out.append(["Pasos ", numero_es(s["pasos"]), ""])
    return out
