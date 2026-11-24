"""Genera dashboard.html (un solo archivo, sin internet) desde data/activities y data/activity_detail."""
import json
from pathlib import Path

ROOT = Path(__file__).parent
# Todas las actividades guardadas (un JSON por actividad). No usar _index_latest.json:
# la sincronización diaria lo reescribe solo con los últimos días.
acts = [json.loads(f.read_text(encoding="utf-8")) for f in (ROOT / "data/activities").glob("*.json")
        if not f.name.startswith("_")]


def rnd(v, n=1):
    return None if v is None else round(v, n)


KEYS = ["activityId", "activityName", "startTimeLocal", "distance", "duration", "calories", "averageHR",
        "maxHR", "elevationGain", "averageSpeed", "aerobicTrainingEffect", "vO2MaxValue",
        "activityTrainingLoad", "locationName"]
rows = []
for a in acts:
    r = {k: a.get(k) for k in KEYS}
    r["type"] = a["activityType"]["typeKey"]
    r["fs"] = [rnd(a.get("fastestSplit_1000"), 0), rnd(a.get("fastestSplit_1609"), 0), rnd(a.get("fastestSplit_5000"), 0)]
    for k in ("distance", "duration", "averageSpeed"):
        r[k] = rnd(r[k], 2)
    rows.append(r)
rows.sort(key=lambda r: r["startTimeLocal"], reverse=True)

MAXPTS = 160


def down(v, step):
    return None if v is None else v[::step]


DET = {}
for r in rows:
    f = ROOT / "data/activity_detail" / f"{r['activityId']}.json"
    if not f.exists():
        continue
    d = json.loads(f.read_text(encoding="utf-8"))
    o = {}
    o["laps"] = [[rnd(l.get("distance"), 0), rnd(l.get("duration"), 0), l.get("averageHR"), l.get("maxHR"),
                  rnd(l.get("averageSpeed"), 3), l.get("elevationGain"), rnd(l.get("averageRunCadence"), 0),
                  l.get("averagePower")] for l in (d.get("splits") or {}).get("lapDTOs", [])]
    o["zones"] = [[z["zoneNumber"], round(z["secsInZone"]), z["zoneLowBoundary"]] for z in (d.get("hr_zones") or [])]
    w = d.get("weather") or {}
    if w.get("temp") is not None:
        o["wx"] = [round((w["temp"] - 32) * 5 / 9), w.get("relativeHumidity"), w.get("windSpeed")]
    s = d.get("series") or {}
    idx = {m["key"]: m["metricsIndex"] for m in s.get("metricDescriptors", [])}
    ms = [m["metrics"] for m in s.get("activityDetailMetrics", [])]
    if ms:
        step = max(1, len(ms) // MAXPTS)
        ms = ms[::step]

        def col(key, n=1):
            i = idx.get(key)
            return None if i is None else [rnd(m[i], n) for m in ms]
        ss = {"t": col("sumDuration", 0), "hr": col("directHeartRate", 0), "sp": col("directSpeed", 2),
              "el": col("directElevation", 0), "cad": col("directRunCadence", 0), "pw": col("directPower", 0)}
        o["s"] = {k: v for k, v in ss.items() if v and any(x is not None for x in v)}
    sets = []
    for st in (d.get("exercise_sets") or {}).get("exerciseSets", []) or []:
        if st.get("setType") != "ACTIVE":
            continue
        ex = (st.get("exercises") or [{}])[0]
        sets.append([ex.get("name") or ex.get("category"), st.get("repetitionCount"), st.get("weight"),
                     round(st.get("duration") or 0)])
    if sets:
        o["sets"] = sets
    DET[r["activityId"]] = o

# Plan hacia la media maratón de Madrid (4/4/2027). Semana = lunes. [nº, inicio, fase, km, larga, sesión clave, carrera]
PLAN = {
    "races": [
        ["2026-11-22", "Zara Athleticz Speed Run", "10K", 0],
        ["2026-12-13", "10K Alcobendas", "10K", 0],
        ["2027-02-14", "Carrera de la Primavera", "16K", 1],
        ["2027-03-07", "MiniTragamillas Collado Villalba", "10,5K", 0],
        ["2027-04-04", "Media Maratón de Madrid", "21,1K", 0],
        ["2027-04-18", "Marcha contra el Cáncer", "10K", 1],
    ],
    # Detalle de la sesión de calidad de cada semana: [paso, qué hacer]
    "detail": {
        0: [["Calentamiento", "15 min suave"], ["Series", "5 x (300 m a 4:50–5:05 /km · 1:30 recuperación · 800 m a 5:15–5:30 /km · 2:00 descanso)"], ["Enfriamiento", "10 min suave"], ["Ojo", "Sesión del club, 4 días antes de Zara: ritmos conservadores, acaba con ganas"], ["Garmin", "Ya está en tu reloj: «Club 5x(300+800)»"]],
        1: [["Calentamiento", "15 min suave"], ["Series", "5 x 1000 m de menos a más · 1:45 de recuperación trotando"], ["Ritmos", "1.ª 6:00 · 2.ª 5:50 · 3.ª 5:40 · 4.ª 5:30 · 5.ª 5:20 /km (±5 s)"], ["Enfriamiento", "10 min suave"], ["Por qué así", "Las primeras sueltan las piernas después de Zara y solo la última va algo más rápida que tu ritmo de carrera (5:29). Es la única que aprieta de verdad, así que no adelantes ritmos en las primeras"], ["Ojo", "Si las piernas siguen cargadas, quédate en 5:30 en la última o haz solo 4"], ["Garmin", "Ya está en tu reloj: «Club 5x1000 progresivo»"]],
        2: [["Calentamiento", "15 min suave"], ["Series", "10 x 400 m a 5:20–5:30 /km · 90 s de recuperación trotando"], ["Enfriamiento", "10 min suave"]],
        3: [["Calentamiento", "15 min suave"], ["Series", "5 x 300 m a 4:50–5:00 /km · 1:30 de recuperación"], ["Enfriamiento", "10 min suave"], ["Ojo", "Semana de Alcobendas: series cortas para tener chispa, sin cansarte"]],
        4: [["Calentamiento", "15 min suave"], ["Series", "6 x 200 m relajados a 5:00–5:15 /km · 200 m de trote"], ["Enfriamiento", "10 min suave"], ["Ojo", "3 días después de Alcobendas: solo soltar piernas"]],
        5: [["Calentamiento", "15 min suave + 3 rectas"], ["Series", "8 x 400 m a 5:15–5:25 /km · 90 s de trote"], ["Enfriamiento", "10 min suave"]],
        6: [["Calentamiento", "15 min suave + 3 rectas"], ["Series", "6 x 600 m a 5:20–5:30 /km · 2 min de trote"], ["Enfriamiento", "10 min suave"]],
        7: [["Calentamiento", "15 min suave + 3 rectas"], ["Series", "5 x 1000 m en llano a 5:25–5:35 /km · 2 min de trote"], ["Enfriamiento", "10 min suave"]],
        8: [["Calentamiento", "15 min suave"], ["Series", "6 x 300 m a 5:00–5:10 /km · 1:30 de recuperación"], ["Enfriamiento", "10 min suave"], ["Ojo", "Semana de descarga: que te sobre"]],
        9: [["Calentamiento", "15 min suave + 3 rectas"], ["Series", "4 x 1200 m a 5:30–5:40 /km · 2:30 de trote"], ["Enfriamiento", "10 min suave"]],
        10: [["Calentamiento", "15 min suave + 3 rectas"], ["Series", "10 x 400 m a 5:10–5:20 /km · 75 s de trote"], ["Enfriamiento", "10 min suave"]],
        11: [["Calentamiento", "15 min suave + 3 rectas"], ["Series", "6 x 800 m en llano a 5:15–5:25 /km · 2 min de trote"], ["Enfriamiento", "10 min suave"]],
        12: [["Calentamiento", "15 min suave"], ["Series", "5 x 400 m relajados a 5:20–5:30 /km · 90 s de trote"], ["Enfriamiento", "10 min suave"], ["Ojo", "Semana del 16K: no te cargues"]],
        13: [["Calentamiento", "15 min suave + 3 rectas"], ["Series", "8 x 500 m a 5:15–5:25 /km · 90 s de trote"], ["Enfriamiento", "10 min suave"]],
        14: [["Calentamiento", "15 min suave + 3 rectas"], ["Series", "3 x 2000 m a 5:40–5:50 /km · 3 min de trote"], ["Enfriamiento", "10 min suave"], ["Ojo", "Semana pico: el sábado, la larga más larga"]],
        15: [["Calentamiento", "15 min suave"], ["Series", "6 x 300 m a 5:00 /km · 1:30 de recuperación"], ["Enfriamiento", "10 min suave"], ["Ojo", "Semana de la MiniTragamillas: chispa, no cansancio"]],
        16: [["Calentamiento", "15 min suave + 3 rectas"], ["Series", "6 x 1000 m a ritmo de 10K (5:35–5:45 /km) · 2 min de trote"], ["Enfriamiento", "10 min suave"]],
        17: [["Calentamiento", "15 min suave + 3 rectas"], ["Series", "8 x 600 m a 5:20–5:30 /km · 90 s de trote"], ["Enfriamiento", "10 min suave"]],
        18: [["Calentamiento", "15 min suave + 3 rectas"], ["Series", "5 x 400 m a 5:20–5:30 /km · 90 s de recuperación"], ["Enfriamiento", "10 min suave"], ["Ojo", "Empieza la puesta a punto: menos volumen, misma chispa"]],
        19: [["Calentamiento", "15 min suave"], ["Series", "4 x 400 m a 5:30 /km · 2 min de trote"], ["Enfriamiento", "10 min suave"], ["Ojo", "Semana de la media: solo afinar, nada nuevo"]],
        20: [["Rodaje", "Sin series: 3 días después de la media. Rodaje opcional muy suave"]],
        21: [["Calentamiento", "15 min suave"], ["Series", "6 x 200 m relajados · 200 m de trote"], ["Enfriamiento", "10 min suave"]],
    },
    "weeks": [
        # [sem, inicio, fase, km, larga, sesión clave (miércoles), cuestas / fuerza, carrera]
        [0, "2026-11-16", "Puesta a punto", 24, 0, "Mié: 5x(300+800)", "Sin cuestas ni bajadas nuevas", "Zara 10K (dom 22)"],
        [1, "2026-11-23", "Recuperación", 22, 8, "Mié: 5x1000 m progresivo", "Piernas cargadas por la bajada: sin fuerza dura", ""],
        [2, "2026-11-30", "Afinado", 30, 12, "Mié: 10x400 m", "Mar: 4x20 s bajada suave (3-4 %). Fuerza excéntrica: step-downs 3x8", ""],
        [3, "2026-12-07", "Afinado", 22, 0, "Mié: 5x300 m", "Sin cuestas (semana de carrera)", "Alcobendas 10K (dom 13)"],
        [4, "2026-12-14", "Recuperación", 24, 12, "Mié: 6x200 m relajados", "Fuerza: vuelta suave", ""],
        [5, "2026-12-21", "Base", 30, 13, "Mié: 8x400 m", "Mar: 6x10 s sprint en cuesta al final del rodaje. Larga rolling (+100 m)", ""],
        [6, "2026-12-28", "Base", 33, 15, "Mié: 6x600 m", "Mar: 8x10 s sprint en cuesta + 4x20 s bajada. Larga rolling (+120 m)", ""],
        [7, "2027-01-04", "Base", 35, 16, "Mié: 5x1000 m", "Mar: 6x30 s bajada. Larga rolling (+130 m)", ""],
        [8, "2027-01-11", "Descarga", 28, 12, "Mié: 6x300 m", "Fuerza: menos carga", ""],
        [9, "2027-01-18", "Específica", 37, 17, "Mié: 4x1200 m", "Mar: 8x10 s sprint en cuesta. Larga con bajada controlada (+140 m)", ""],
        [10, "2027-01-25", "Específica", 39, 18, "Mié: 10x400 m", "Mar: 6x30 s bajada. Larga rolling (+150 m)", ""],
        [11, "2027-02-01", "Específica", 40, 19, "Mié: 6x800 m", "Larga con 6 km a ritmo de media", ""],
        [12, "2027-02-08", "Carrera", 34, 0, "Mié: 5x400 m relajados", "Sin bajadas nuevas hasta la carrera; 16K a ~6:25 /km", "16K Primavera (dom 14, prov.)"],
        [13, "2027-02-15", "Recuperación", 34, 15, "Mié: 8x500 m", "Fuerza excéntrica suave. Larga con 4 km a ritmo de media", ""],
        [14, "2027-02-22", "Específica", 42, 20, "Mié: 3x2000 m", "PICO: larga con 10 km a ritmo de media (+150 m)", ""],
        [15, "2027-03-01", "Descarga", 32, 0, "Mié: 6x300 m", "Sin bajadas fuertes antes de la carrera", "MiniTragamillas 10,5K (dom 7)"],
        [16, "2027-03-08", "Específica", 40, 18, "Mié: 6x1000 m", "Larga con 8 km a ritmo de media", ""],
        [17, "2027-03-15", "Específica", 36, 16, "Mié: 8x600 m", "Última fuerza completa. Larga con 6 km a ritmo de media", ""],
        [18, "2027-03-22", "Puesta a punto", 28, 12, "Mié: 5x400 m", "Sin cuestas. Fuerza ligera", ""],
        [19, "2027-03-29", "Carrera", 30, 0, "Mié: 4x400 m", "Nada nuevo", "MEDIA MARATÓN MADRID (dom 4/4)"],
        [20, "2027-04-05", "Recuperación", 10, 0, "Rodaje suave (sin series)", "Descanso muscular", ""],
        [21, "2027-04-12", "Recuperación", 20, 0, "Mié: 6x200 m relajados", "Sin cuestas", "Marcha contra el Cáncer (18/19, prov.)"],
    ],
}

# Peso: pesajes de Garmin (si los hay) y peso del perfil como respaldo
WEIGHT = {"profile": None, "series": []}
try:
    prof = json.loads((ROOT / "data/profile/user_profile.json").read_text(encoding="utf-8"))
    WEIGHT["profile"] = round(prof["userData"]["weight"] / 1000, 1)
except Exception:
    pass
wf = ROOT / "data/weight/body_composition.json"
if wf.exists():
    bc = json.loads(wf.read_text(encoding="utf-8"))
    WEIGHT["series"] = sorted([x["calendarDate"], round(x["weight"] / 1000, 1)]
                              for x in (bc.get("dateWeightList") or []) if x.get("weight"))
# Pesajes apuntados a mano (data/weight/manual.json): mandan sobre los de Garmin del mismo día
mf = ROOT / "data/weight/manual.json"
if mf.exists():
    man = {d: float(w) for d, w in json.loads(mf.read_text(encoding="utf-8")).get("series", [])}
    WEIGHT["series"] = sorted([[d, w] for d, w in WEIGHT["series"] if d not in man] + [[d, w] for d, w in man.items()])
PLAN["weight"] = WEIGHT

# Umbral de lactato: [fecha, velocidad m/s, FC, potencia W]. Garmin guarda la velocidad en décimas de m/s
LT = {}
lf = ROOT / "data/lactate/lactate_threshold.json"
if lf.exists():
    lt = json.loads(lf.read_text(encoding="utf-8"))
    for key, i, f in (("speed", 1, lambda v: round(v * 10, 3)), ("heart_rate", 2, round), ("power", 3, round)):
        for x in lt.get(key) or []:
            if x.get("value") is not None:
                LT.setdefault(x["from"], [x["from"], None, None, None])[i] = f(x["value"])
PLAN["lt"] = sorted(LT.values())

# Pasos y calorías diarias: [fecha, pasos, objetivo, kcal totales, kcal activas]
STATS = []
for f in sorted((ROOT / "data/stats").glob("*.json")):
    try:
        s = json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        continue
    if s.get("totalSteps") is not None or s.get("totalKilocalories"):
        STATS.append([f.stem, s.get("totalSteps") or 0, s.get("dailyStepGoal") or 10000,
                      round(s.get("totalKilocalories") or 0), round(s.get("activeKilocalories") or 0)])
PLAN["stats"] = STATS


def jload(p):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def hrs(s):
    return None if not s else round(s / 3600, 2)


# Recuperación diaria: [fecha, sueño h, puntuación, profundo h, REM h, VFC noche, VFC 7d, estado VFC,
#  banda baja, banda alta, FC reposo, Body Battery al despertar, BB máx, BB mín, estrés medio]
HEALTH = []
for f in sorted((ROOT / "data/stats").glob("*.json")):
    s = jload(f) or {}
    sl = (jload(ROOT / "data/sleep" / f.name) or {}).get("dailySleepDTO") or {}
    hv = (jload(ROOT / "data/hrv" / f.name) or {}).get("hrvSummary") or {}
    bl = hv.get("baseline") or {}
    stress = s.get("averageStressLevel")
    HEALTH.append([f.stem, hrs(sl.get("sleepTimeSeconds")), ((sl.get("sleepScores") or {}).get("overall") or {}).get("value"),
                   hrs(sl.get("deepSleepSeconds")), hrs(sl.get("remSleepSeconds")),
                   hv.get("lastNightAvg"), hv.get("weeklyAvg"), hv.get("status"), bl.get("balancedLow"), bl.get("balancedUpper"),
                   s.get("restingHeartRate"), s.get("bodyBatteryAtWakeTime"), s.get("bodyBatteryHighestValue"),
                   s.get("bodyBatteryLowestValue"), stress if stress is not None and stress >= 0 else None])
PLAN["health"] = HEALTH

# VO2 max semanal [fecha, valor] y predicciones de carrera [fecha, 5K, 10K, media, maratón] en segundos
perf = ROOT / "data/performance"
PLAN["vo2"] = sorted([g["calendarDate"], g.get("vo2MaxPreciseValue") or g.get("vo2MaxValue")]
                     for g in ((x or {}).get("generic") for x in (jload(perf / "vo2max.json") or []))
                     if g and g.get("calendarDate") and (g.get("vo2MaxPreciseValue") or g.get("vo2MaxValue")))
PLAN["pred"] = sorted({x["calendarDate"]: [x["calendarDate"], x.get("time5K"), x.get("time10K"), x.get("timeHalfMarathon"),
                                           x.get("timeMarathon")]
                       for x in (jload(perf / "race_predictions.json") or []) if x and x.get("calendarDate")}.values())

# Resumen del entrenador personal (coach.py): se recalcula en cada generación
from coach import coach as _coach
try:
    _lthr = (jload(ROOT / "data/profile/user_profile.json") or {}).get("userData", {}).get("lactateThresholdHeartRate")
    PLAN["coach"] = _coach(rows, DET, PLAN, lthr=_lthr)
except Exception as e:  # el dashboard se genera aunque falle el análisis
    print("Aviso: no se pudo generar el resumen del entrenador:", e)
    PLAN["coach"] = None

TEMPLATE = r"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mis entrenamientos</title><meta name="color-scheme" content="light dark">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%F0%9F%8F%83%3C/text%3E%3C/svg%3E">
<style>
:root{--bg:#f4f5f7;--card:#fff;--tx:#14181f;--mut:#667085;--bd:#e6e8ec;--ac:#2563eb;--sh:0 1px 2px rgba(16,24,40,.06)}
@media(prefers-color-scheme:dark){:root{--bg:#0d1014;--card:#161a20;--tx:#e9ecf1;--mut:#97a0ad;--bd:#262c35;--ac:#6ea0ff;--sh:none}}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--tx);font:14px/1.45 system-ui,-apple-system,Segoe UI,sans-serif}
.wrap{max-width:1180px;margin:auto;padding:0 16px 40px}
header{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--bd)}
.hd{display:flex;gap:12px;align-items:center;flex-wrap:wrap;padding:10px 0}
h1{font-size:18px;margin:0;margin-right:auto}
.tabs,.seg{display:flex;background:var(--card);border:1px solid var(--bd);border-radius:9px;padding:2px}
.tabs button,.seg button{border:0;background:none;color:var(--mut);padding:6px 12px;border-radius:7px;font:inherit;cursor:pointer}
.tabs button.on,.seg button.on{background:var(--ac);color:#fff}
.chips{display:flex;gap:6px;flex-wrap:wrap;padding:0 0 10px}
.chip{border:1px solid var(--bd);background:var(--card);color:var(--tx);border-radius:99px;padding:4px 10px;font:inherit;font-size:12px;cursor:pointer;display:flex;gap:6px;align-items:center}
.chip.on{border-color:var(--ac);box-shadow:0 0 0 1px var(--ac)}.chip i{width:8px;height:8px;border-radius:50%}
.chip em{font-style:normal;color:var(--mut)}
.grid{display:grid;gap:12px;grid-template-columns:repeat(12,1fr);margin-top:14px}
.card{background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:14px;box-shadow:var(--sh);min-width:0}
.c3{grid-column:span 3}.c4{grid-column:span 4}.c5{grid-column:span 5}.c6{grid-column:span 6}.c7{grid-column:span 7}.c8{grid-column:span 8}.c12{grid-column:span 12}
@media(max-width:860px){.c3{grid-column:span 6}.c4,.c5,.c6,.c7,.c8{grid-column:span 12}}
h2{font-size:12px;text-transform:uppercase;letter-spacing:.04em;margin:0 0 10px;color:var(--mut);font-weight:600;display:flex;justify-content:space-between;align-items:center}
.kpi b{display:block;font-size:26px;letter-spacing:-.02em;line-height:1.1}.kpi span{color:var(--mut);font-size:12px}.kpi small{color:var(--mut)}
svg{display:block;width:100%;height:auto;overflow:visible}svg text{fill:var(--mut);font-size:10px}
#tip{position:fixed;pointer-events:none;background:#111827;color:#fff;font-size:12px;padding:5px 8px;border-radius:6px;display:none;z-index:50;white-space:nowrap}
.list{display:grid;gap:8px;margin-top:14px}
.tools{display:flex;gap:8px;margin-top:14px;flex-wrap:wrap}
input,select{background:var(--card);color:var(--tx);border:1px solid var(--bd);border-radius:8px;padding:7px 10px;font:inherit}
input{flex:1;min-width:160px}
.act{display:grid;grid-template-columns:44px 1fr auto;gap:12px;align-items:center;background:var(--card);border:1px solid var(--bd);border-radius:12px;padding:10px 12px;cursor:pointer;box-shadow:var(--sh)}
.act:hover{border-color:var(--ac)}
.ic{width:44px;height:44px;border-radius:11px;display:grid;place-items:center;font-size:21px}
.act .n{font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.act .s{color:var(--mut);font-size:12px}
.act .m{display:flex;gap:16px;text-align:right}.act .m div b{display:block;font-size:15px}.act .m span{font-size:11px;color:var(--mut)}
@media(max-width:620px){.act .m div:nth-child(n+3){display:none}.act .m{gap:12px}}
#dr{position:fixed;inset:0;background:rgba(0,0,0,.45);display:none;z-index:20}
#drc{position:absolute;right:0;top:0;bottom:0;width:min(760px,100%);background:var(--bg);overflow:auto;padding:16px;box-shadow:-8px 0 30px rgba(0,0,0,.25)}
.back{border:1px solid var(--bd);background:var(--card);color:var(--tx);border-radius:8px;padding:6px 12px;cursor:pointer;font:inherit}
.kp{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:8px;margin:12px 0}
.kp div{background:var(--card);border:1px solid var(--bd);border-radius:10px;padding:8px 10px}.kp b{display:block;font-size:17px}.kp span{font-size:11px;color:var(--mut)}
table{width:100%;border-collapse:collapse;font-size:13px}th,td{padding:6px 8px;border-bottom:1px solid var(--bd);text-align:right;white-space:nowrap}
th{color:var(--mut);font-weight:600;font-size:11px}td:first-child,th:first-child{text-align:left}
.tw{overflow:auto;max-height:340px}
.zb{display:flex;height:26px;border-radius:7px;overflow:hidden;gap:2px}.zb i{display:block;min-width:2px}
.zl{display:flex;gap:12px;flex-wrap:wrap;margin-top:6px;font-size:12px;color:var(--mut)}
.pb{display:inline-block;height:8px;border-radius:4px;background:var(--ac);vertical-align:middle;margin-left:6px}
.empty{color:var(--mut);padding:30px;text-align:center}
.cg{display:grid;grid-template-columns:repeat(7,minmax(0,1fr)) 64px;gap:4px}
.ch{font-size:11px;color:var(--mut);text-align:center;padding:2px 0}
.cc{min-height:86px;border:1px solid var(--bd);border-radius:8px;padding:4px;cursor:pointer;display:flex;flex-direction:column;gap:3px;min-width:0;overflow:hidden}
.cc.out{opacity:.4}.cc.td{border-color:var(--ac);box-shadow:0 0 0 1px var(--ac)}.cc.sel{background:var(--bg)}.cc.rc{border-color:#ef4444}
.cc .dn{font-size:11px;color:var(--mut)}
.chip2{font-size:10.5px;line-height:1.25;border-radius:5px;padding:2px 4px;overflow:hidden}.chip2 .lb{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.chip2 b{font-weight:600}
.done{font-size:10.5px;color:#16a34a;font-weight:600}
.cc.sm2{cursor:default;align-items:center;justify-content:center;text-align:center;background:var(--bg)}.cc.sm2 b{font-size:14px}.cc.sm2 span{font-size:10px;color:var(--mut)}
@media(max-width:620px){.cg{grid-template-columns:repeat(7,minmax(0,1fr)) 44px;gap:2px}.cc{min-height:60px;padding:2px}.chip2 .lb{display:none}.cc.sm2 b{font-size:11px}}
/* ===== capa de diseño ===== */
[hidden]{display:none!important}
:root{--bg:#f5f6f8;--card:#fff;--tx:#0f172a;--mut:#64748b;--bd:#e5e7eb;--ac:#2563eb;--sh:0 1px 2px rgba(15,23,42,.04),0 1px 3px rgba(15,23,42,.05);--r:14px;color-scheme:light}
@media(prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#0b0e13;--card:#141922;--tx:#e8ecf2;--mut:#94a0b2;--bd:#232a35;--ac:#6ea0ff;--sh:none;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#0b0e13;--card:#141922;--tx:#e8ecf2;--mut:#94a0b2;--bd:#232a35;--ac:#6ea0ff;--sh:none;color-scheme:dark}
body{font:14px/1.5 Inter,"Segoe UI",system-ui,-apple-system,sans-serif;-webkit-font-smoothing:antialiased;font-variant-numeric:tabular-nums}
header{background:color-mix(in srgb,var(--bg) 85%,transparent)}
.hd{padding:12px 0}
.brand{display:flex;align-items:center;gap:10px;margin-right:auto;min-width:0}
.logo{width:36px;height:36px;border-radius:10px;background:linear-gradient(135deg,#2563eb,#7c3aed);display:grid;place-items:center;font-size:18px;flex:none}
.brand h1{font-size:17px;font-weight:700;letter-spacing:-.01em;margin:0}.brand small{display:block;color:var(--mut);font-size:12px;font-weight:400}
.tabs button,.seg button{font-weight:500;transition:background .15s,color .15s}.tabs button:hover:not(.on),.seg button:hover:not(.on){color:var(--tx)}
.icon-btn{border:1px solid var(--bd);background:var(--card);color:var(--tx);border-radius:9px;width:36px;height:36px;cursor:pointer;font-size:16px}
.card{border-radius:var(--r);padding:16px;transition:box-shadow .15s,border-color .15s}
h2{font-size:11.5px;letter-spacing:.06em;margin-bottom:12px}
.kpi b{font-size:28px;font-weight:700}
.grid{gap:14px;margin-top:16px}
button:focus-visible,.act:focus-visible,.cc:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid var(--ac);outline-offset:2px}
.act{transition:border-color .15s,transform .15s}.act:hover{transform:translateY(-1px)}
.cc{transition:border-color .15s,background .15s}.cc[data-k]:hover{border-color:var(--ac)}
#dr{backdrop-filter:blur(2px)}
#drc{padding:20px;animation:sl .2s ease-out}#drc .back{position:sticky;top:0;z-index:3;box-shadow:var(--sh)}
@keyframes sl{from{transform:translateX(28px);opacity:0}to{transform:none;opacity:1}}
.hero{display:grid;grid-template-columns:1.5fr 1fr 1fr;gap:14px;margin-top:16px}
.hero .card{display:flex;flex-direction:column;gap:6px}
.hero .big{font-size:20px;font-weight:700;letter-spacing:-.01em;line-height:1.25}
.hero .row{display:flex;align-items:center;gap:12px}
.btn{align-self:flex-start;border:0;background:var(--ac);color:#fff;border-radius:9px;padding:8px 14px;font:inherit;font-weight:600;cursor:pointer;margin-top:auto}
.bar{height:8px;border-radius:99px;background:var(--bd);overflow:hidden}.bar i{display:block;height:100%;border-radius:99px;background:var(--ac)}
@media(max-width:860px){.hero{grid-template-columns:1fr}}
.cv{display:flex;gap:10px;align-items:center;flex-wrap:wrap}.cv i{width:14px;height:14px;border-radius:50%;flex:none}.cv b{font-size:19px}
.cmsg{font-size:15px;line-height:1.6;margin-top:10px}
.ckp{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px}.ckp div{background:var(--bg);border:1px solid var(--bd);border-radius:10px;padding:10px 12px}.ckp b{display:block;font-size:22px;font-weight:700}.ckp span{color:var(--mut);font-size:12px}
.ag{margin-top:10px}.agh{display:flex;justify-content:space-between;gap:10px;align-items:flex-start}.agh .pl{cursor:pointer}
.agv{font-size:12px;font-weight:600;padding:3px 10px;border-radius:999px;max-width:55%;text-align:right;flex:none}
.aga{padding:5px 0;cursor:pointer;color:var(--ac)}.agr{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.agr span{background:var(--bg);border:1px solid var(--bd);border-radius:8px;padding:3px 8px;font-size:12px;color:var(--mut)}.agr b{color:var(--tx)}
.agn{margin:10px 0 0;font-size:14px;line-height:1.5}.agw{margin:22px 2px 2px;font-weight:600;color:var(--mut);font-size:13px;display:flex;justify-content:space-between;gap:8px}
.cl{display:grid;gap:10px}.cl>div{display:grid;grid-template-columns:30px 1fr;gap:8px;align-items:start}.cl .e{font-size:20px;line-height:1.2}.cl b{display:block}.cl span{color:var(--mut)}
.cg2 h2 b{color:#16a34a}.cw2 h2 b{color:#d97706}
footer{color:var(--mut);font-size:12px;text-align:center;padding:28px 16px 36px}
@media(max-width:620px){.brand small{display:none}.tabs button,.seg button{padding:6px 9px}
 .tabs{max-width:100%;overflow-x:auto;scrollbar-width:none}.tabs button{flex:none}
 header{position:static}.hd{gap:8px}.chips{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;padding-bottom:12px}.chips::-webkit-scrollbar{display:none}.chip{flex:none}}
</style></head><body>
<header><div class="wrap">
 <div class="hd"><div class="brand"><div class="logo">🏃</div><div><h1>Mis entrenamientos</h1><small>Media de Madrid · 4 abr 2027 · actualizado __BUILT__</small></div></div>
  <button class="icon-btn" id="theme" title="Cambiar tema" aria-label="Cambiar tema">◐</button>
  <div class="seg" id="rng"><button data-r="30">30 días</button><button data-r="90">90 días</button><button data-r="0" class="on">Todo</button></div>
  <div class="tabs" id="tabs"><button data-t="hoy" class="on">Hoy</button><button data-t="rs">Resumen</button><button data-t="ag">Agenda</button><button data-t="rd">Rendimiento</button><button data-t="ls">Entrenamientos</button><button data-t="pl">Plan</button><button data-t="nu">Nutrición</button></div></div>
 <div class="chips" id="chips"></div>
</div></header>
<div class="wrap"><div id="hoy"></div><div id="rs" hidden></div><div id="ag" hidden></div><div id="rd" hidden></div><div id="ls" hidden></div><div id="pl" hidden></div><div id="nu" hidden></div></div>
<footer>Datos de Garmin Connect · __NACT__ actividades · generado el __BUILT__</footer>
<div id="dr" role="dialog" aria-modal="true"><div id="drc"></div></div><div id="tip"></div>
<script id="dj" type="application/json">__DATA__</script>
<script id="xj" type="application/json">__DET__</script>
<script id="pj" type="application/json">__PLAN__</script>
<script>
const D=JSON.parse(dj.textContent),X=JSON.parse(xj.textContent);
const T={running:['Carrera','🏃','#f97316'],treadmill_running:['Cinta','🏃','#fb923c'],strength_training:['Fuerza','🏋️','#8b5cf6'],pilates:['Pilates','🧘','#ec4899'],yoga:['Yoga','🧘‍♂️','#14b8a6'],cycling:['Ciclismo','🚴','#22c55e'],indoor_cycling:['Spinning','🚴','#16a34a'],paddelball:['Pádel','🎾','#eab308'],walking:['Caminata','🚶','#0ea5e9']};
const ti=t=>T[t]||[t.replace(/_/g,' '),'⏱️','#64748b'];
const RUN=t=>t==='running'||t==='treadmill_running';
const $=s=>document.querySelector(s),pad=n=>String(n).padStart(2,'0');
const fT=s=>{s=Math.round(s);const h=Math.floor(s/3600),m=Math.floor(s%3600/60);return h?`${h}h ${pad(m)}m`:`${m}:${pad(s%60)}`};
const fP=v=>{if(!(v>0.3))return'–';const m=1000/v/60;return Math.floor(m)+':'+pad(Math.round(m%1*60)%60)};
const fD=s=>new Date(s.replace(' ','T')).toLocaleDateString('es',{day:'numeric',month:'short',year:'2-digit'});
const dayKey=s=>s.slice(0,10);
const iso=d=>d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate());
const wkOf=s=>{const x=new Date(s.slice(0,10)+'T00:00');x.setDate(x.getDate()-((x.getDay()+6)%7));return iso(x)};
const tip=$('#tip');
function tipOn(e,h){tip.innerHTML=h;tip.style.display='block';tip.style.left=Math.min(e.clientX+12,innerWidth-tip.offsetWidth-8)+'px';tip.style.top=(e.clientY+14)+'px'}
const tipOff=()=>tip.style.display='none';
let st={range:0,type:'all',tab:'hoy',q:'',sort:'date',met:'km',pm:'',pd:''};
const cutoff=()=>st.range?iso(new Date(Date.now()-st.range*864e5)):'';
const filt=()=>D.filter(r=>(st.type==='all'||r.type===st.type)&&r.startTimeLocal.slice(0,10)>=cutoff());

/* ---------- gráficos ---------- */
function bars(el,data,{fmt=v=>v,color='var(--ac)',h=190,colors}={}){
 const W=640,p=30,n=data.length;if(!n){el.innerHTML='<div class="empty">Sin datos</div>';return}
 const mx=Math.max(1e-9,...data.map(d=>d[1])),bw=(W-p)/n,ch=h-p-8;
 let s=`<svg viewBox="0 0 ${W} ${h}">`;
 for(let i=0;i<=3;i++){const y=8+ch*(1-i/3);s+=`<line x1="${p}" x2="${W}" y1="${y}" y2="${y}" stroke="var(--bd)"/><text x="${p-4}" y="${y+3}" text-anchor="end">${fmt(mx*i/3)}</text>`}
 data.forEach((d,i)=>{const bh=ch*d[1]/mx,x=p+i*bw;
  s+=`<rect data-i="${i}" x="${x+bw*.12}" y="${8+ch-bh}" width="${bw*.76}" height="${Math.max(bh,0)}" rx="${Math.min(3,bw/4)}" fill="${colors?colors[i]:color}"/>`;
  if(n<=14||i%Math.ceil(n/10)==0)s+=`<text x="${x+bw/2}" y="${h-10}" text-anchor="middle">${d[2]||d[0]}</text>`});
 el.innerHTML=s+'</svg>';
 el.querySelectorAll('rect').forEach(r=>{const d=data[+r.dataset.i];r.onmousemove=e=>tipOn(e,`<b>${d[3]||d[0]}</b><br>${fmt(d[1])}`);r.onmouseleave=tipOff;r.style.opacity=.9;})}
function line(el,xs,sers,{h=150,xfmt=v=>v,invert=false,W=640,dots=false}={}){
 // sers:[{y:[],color,fmt,label}]
 const p=38,H=h,x0=xs[0],x1=xs.at(-1)||1;
 const S=sers.map(q=>{const v=q.y.filter(a=>a!=null);let lo=Math.min(...v),hi=Math.max(...v);if(!v.length){return null}if(hi==lo){hi+=1;lo-=1}const pd=(hi-lo)*.08;return{...q,lo:lo-pd,hi:hi+pd}}).filter(Boolean);
 if(!S.length||xs.length<2){el.innerHTML='<div class="empty">Sin datos</div>';return}
 const X_=v=>p+(W-p-6)*(v-x0)/(x1-x0||1);
 const Y=(q,v)=>{const f=(v-q.lo)/(q.hi-q.lo);return 8+(H-26)*(invert?f:1-f)};
 let s=`<svg viewBox="0 0 ${W} ${H}">`;
 const q0=S[0];for(let i=0;i<=2;i++){const v=q0.lo+(q0.hi-q0.lo)*i/2,y=Y(q0,v);s+=`<line x1="${p}" x2="${W-6}" y1="${y}" y2="${y}" stroke="var(--bd)"/><text x="${p-4}" y="${y+3}" text-anchor="end">${q0.fmt(v)}</text>`}
 S.forEach(q=>{let d='';q.y.forEach((v,i)=>{if(v!=null)d+=(d&&q.y[i-1]!=null?'L':'M')+X_(xs[i]).toFixed(1)+' '+Y(q,v).toFixed(1)});
  s+=`<path d="${d}" fill="none" stroke="${q.color}" stroke-width="1.8" stroke-linejoin="round"/>`;
  if(dots)q.y.forEach((v,i)=>{if(v!=null)s+=`<circle cx="${X_(xs[i]).toFixed(1)}" cy="${Y(q,v).toFixed(1)}" r="${i===q.y.length-1?3.5:2}" fill="${q.color}"/>`})});
 s+=`<text x="${p}" y="${H-4}">${xfmt(x0)}</text><text x="${W-6}" y="${H-4}" text-anchor="end">${xfmt(x1)}</text>`;
 s+=`<line id="cx" y1="8" y2="${H-18}" stroke="var(--mut)" opacity="0" /><rect class="hov" x="${p}" y="0" width="${W-p}" height="${H-14}" fill="transparent"/></svg>`;
 el.innerHTML=s;const svg=el.firstChild,ov=svg.querySelector('.hov'),cx=svg.querySelector('#cx');
 ov.onmousemove=e=>{const r=svg.getBoundingClientRect(),fx=(e.clientX-r.left)/r.width*W,t=x0+(fx-p)/(W-p-6)*(x1-x0);
  let b=0,bd=1e18;xs.forEach((v,i)=>{const dd=Math.abs(v-t);if(dd<bd){bd=dd;b=i}});
  cx.setAttribute('x1',X_(xs[b]));cx.setAttribute('x2',X_(xs[b]));cx.setAttribute('opacity',.6);
  tipOn(e,`<b>${xfmt(xs[b])}</b>`+S.map(q=>`<br><span style="color:${q.color}">●</span> ${q.label}: ${q.y[b]==null?'–':q.fmt(q.y[b])}`).join(''))};
 ov.onmouseleave=()=>{tipOff();cx.setAttribute('opacity',0)}}

/* ---------- RESUMEN ---------- */
/* ---------- portada: hoy, próxima carrera, semana ---------- */
function hero(){
 const today=iso(new Date()),M=dayPlan(),p=M[today];
 const nx=PL.races.find(r=>r[0]>=today);
 const d0=new Date(today+'T00:00');d0.setDate(d0.getDate()-((d0.getDay()+6)%7));
 let pk=0,ak=0;for(let i=0;i<7;i++){const x=new Date(d0);x.setDate(x.getDate()+i);const k=iso(x);pk+=(M[k]&&M[k].km)||0;
  D.forEach(r=>{if(RUN(r.type)&&dayKey(r.startTimeLocal)===k)ak+=r.distance/1000})}
 const days=nx?Math.round((new Date(nx[0]+'T00:00')-new Date(today+'T00:00'))/864e5):0;
 const last=D[0];
 return `<div class="hero">`+
  `<div class="card" style="border-left:4px solid ${p?COL[p.t]:'var(--bd)'}"><h2>Hoy · ${fD(today+' 00:00')}</h2>${p?`<div class="row"><div class="ic" style="background:${COL[p.t]}22">${ICO[p.t]||'😴'}</div><div><div class="big">${p.label}</div><div class="sm">${p.km?p.km+' km · ':''}${(nutDay(today,p)||{}).kcal||''} kcal</div></div></div><button class="btn" onclick="openSession('${today}')">Ver sesión</button>`:'<div class="big">Fuera del plan</div>'}</div>`+
  `<div class="card"><h2>Próxima carrera</h2>${nx?`<div class="big">${nx[1]}</div><div class="sm">${nx[2]} · ${fD(nx[0]+' 00:00')}${nx[3]?' · fecha provisional':''}</div><div style="font-size:30px;font-weight:700;margin-top:auto">${days===0?'¡Hoy!':days+' días'}</div>`:'<div class="sm">Sin carreras próximas</div>'}</div>`+
  `<div class="card"><h2>Esta semana</h2><div class="big">${ak.toFixed(1)} <span class="sm">de ${Math.round(pk)} km</span></div><div class="bar"><i style="width:${pk?Math.min(100,ak/pk*100):0}%"></i></div><div class="sm" style="margin-top:auto">Última actividad: <a href="#" style="color:var(--ac)" onclick="openAct(${last.activityId});return false">${last.activityName||ti(last.type)[0]}</a> · ${fD(last.startTimeLocal)}</div></div>`+
 `</div>`}
/* ---------- umbral de lactato ---------- */
// PL.lt: [fecha, m/s, FC, W]
const LTS=[['Ritmo',1,'#f97316'],['FC',2,'#ef4444'],['Potencia',3,'#8b5cf6']];
function ltPts(i){return (PL.lt||[]).filter(r=>r[i]!=null)}
function ltCard(){
 const L=PL.lt||[];if(!L.length)return '';
 const fd=d=>new Date(d+'T00:00').toLocaleDateString('es',{day:'numeric',month:'short',year:'2-digit'});
 const wt=(PL.weight.series.at(-1)||[])[1]||PL.weight.profile;
 const kpi=([n,i,c])=>{const P=ltPts(i);if(!P.length)return '';const a=P.at(-1),b=P.at(-2),f=P[0];
  const val=i===1?fP(a[1])+' <small>/km</small>':i===2?a[2]+' <small>ppm</small>':a[3]+' <small>W</small>';
  // diferencia: en ritmo, segundos por km (negativo = más rápido = mejor)
  const dif=(x,y)=>i===1?Math.round(1000/x[1]-1000/y[1]):x[i]-y[i];
  const good=v=>i===1?v<0:i===3?v>0:null;
  const ch=(v,txt)=>{if(!v)return `<span class="sm">= ${txt}</span>`;const g=good(v),u=i===1?' s/km':i===2?' ppm':' W';
   return `<span style="color:${g==null?'var(--mut)':g?'#16a34a':'#dc2626'};font-weight:600">${v>0?'+':'−'}${Math.abs(v)}${u}</span> <span class="sm">${txt}</span>`};
  return `<div class="card c4" style="border-top:3px solid ${c}"><h2>${n} en umbral</h2><div style="font-size:30px;font-weight:700;letter-spacing:-.02em">${val}</div>`+
   (i===3&&wt?`<div class="sm">${(a[3]/wt).toFixed(2)} W/kg con ${wt} kg</div>`:'')+
   `<div style="margin-top:6px">${b?ch(dif(a,b),'desde el '+fd(b[0])):''}</div><div>${P.length>1?ch(dif(a,f),'desde el '+fd(f[0])):''}</div>`+
   `<div id="lt${i}" style="margin-top:8px"></div></div>`};
 return `<div class="grid"><div class="card c12" style="border-left:4px solid #f97316;padding-bottom:10px"><h2>Umbral de lactato <small style="text-transform:none;letter-spacing:0">· estimación de Garmin · última actualización ${fd(L.at(-1)[0])} · ${L.length} mediciones</small></h2>`+
  `<div class="sm">Ritmo, pulso y potencia que puedes mantener ~1 h. Garmin lo recalcula tras carreras exigentes; si el ritmo baja con la misma FC, estás mejorando.</div></div>`+
  LTS.map(kpi).join('')+`</div>`}
function ltCharts(){
 const xf=v=>new Date(v).toLocaleDateString('es',{day:'numeric',month:'short',year:'2-digit'}),fm=v=>Math.floor(v)+':'+pad(Math.round(v%1*60)%60);
 LTS.forEach(([n,i,c])=>{const el=$('#lt'+i);if(!el)return;const P=ltPts(i);
  line(el,P.map(r=>+new Date(r[0]+'T00:00')),[{y:P.map(r=>i===1?1000/r[1]/60:r[i]),color:c,label:n,
   fmt:i===1?v=>fm(v)+' /km':i===2?v=>Math.round(v)+' ppm':v=>Math.round(v)+' W'}],{W:Math.max(260,el.clientWidth||320),h:140,invert:i===1,xfmt:xf,dots:true})})}
let ltRz;addEventListener('resize',()=>{clearTimeout(ltRz);ltRz=setTimeout(ltCharts,150)});
/* ---------- pasos y calorías ---------- */
function daily(){
 const S=PL.stats||[];if(!S.length)return '';
 const t=S.at(-1),last=S.slice(-30),l7=S.slice(-8,-1);
 const avg=(a,i)=>Math.round(a.reduce((x,r)=>x+r[i],0)/(a.length||1));
 const pct=Math.min(100,t[1]/t[2]*100),ok=last.filter(r=>r[1]>=r[2]).length;
 const nf=v=>v.toLocaleString('es-ES');
 return `<div class="grid"><div class="card c4"><h2>Pasos y calorías · ${fD(t[0]+' 00:00')}</h2>
  <div style="display:flex;justify-content:space-between;align-items:baseline"><b style="font-size:28px">${nf(t[1])}</b><span class="sm">pasos de ${nf(t[2])}</span></div>
  <div class="bar" style="margin:6px 0 14px"><i style="width:${pct}%;background:${t[1]>=t[2]?'#22c55e':'var(--ac)'}"></i></div>
  <div style="display:flex;justify-content:space-between;align-items:baseline"><b style="font-size:28px">${nf(t[3])}</b><span class="sm">kcal quemadas hoy</span></div>
  <div class="sm">${nf(t[4])} activas + ${nf(t[3]-t[4])} en reposo · el día aún no ha terminado</div>
  <div class="kp" style="margin-bottom:0"><div><b>${nf(avg(l7,1))}</b><span>pasos/día · 7 días</span></div><div><b>${nf(avg(l7,3))}</b><span>kcal/día · 7 días</span></div><div><b>${ok}/${last.length}</b><span>días con objetivo (30 d)</span></div></div></div>
  <div class="card c8"><h2>Últimos 30 días <span class="seg" id="dm"><button data-m="0" class="${!st.dm?'on':''}">tabla</button><button data-m="1" class="${st.dm===1?'on':''}">gráfica pasos</button><button data-m="3" class="${st.dm===3?'on':''}">gráfica calorías</button></span></h2><div id="dg"></div></div></div>`}
function dailyTable(el){
 const S=(PL.stats||[]).slice(-30).reverse(),nf=v=>v.toLocaleString('es-ES'),A={};
 D.forEach(r=>{const k=dayKey(r.startTimeLocal);(A[k]=A[k]||[]).push(ti(r.type)[1])});
 el.innerHTML=`<div class="tw" style="max-height:420px"><table><thead><tr><th>Fecha</th><th>Pasos</th><th>Objetivo</th><th style="text-align:left;min-width:90px">%</th><th>Kcal totales</th><th>Activas</th><th>Reposo</th><th style="text-align:left">Actividad</th></tr></thead><tbody>${S.map(r=>{const p=Math.round(r[1]/r[2]*100),ok=r[1]>=r[2];
  return `<tr><td>${new Date(r[0]+'T00:00').toLocaleDateString('es',{weekday:'short',day:'numeric',month:'short'})}</td><td><b>${nf(r[1])}</b></td><td>${nf(r[2])}</td><td style="text-align:left"><span style="display:inline-block;width:50px;height:6px;border-radius:3px;background:var(--bd);vertical-align:middle;margin-right:6px"><i style="display:block;height:6px;border-radius:3px;width:${Math.min(100,p)}%;background:${ok?'#22c55e':'#94a3b8'}"></i></span>${p}%</td><td><b>${nf(r[3])}</b></td><td>${nf(r[4])}</td><td>${nf(r[3]-r[4])}</td><td style="text-align:left">${(A[r[0]]||[]).join(' ')}</td></tr>`}).join('')}</tbody></table></div>`}
function dailyChart(){const el=$('#dg');if(!el)return;
 document.querySelectorAll('#dm button').forEach(b=>b.onclick=()=>{st.dm=+b.dataset.m;document.querySelectorAll('#dm button').forEach(x=>x.classList.toggle('on',x===b));dailyChart()});
 if(!st.dm)return dailyTable(el);
 const S=(PL.stats||[]).slice(-30),m=st.dm===3?3:1;
 bars(el,S.map(r=>[r[0],r[m],r[0].slice(8)+'/'+r[0].slice(5,7),fD(r[0]+' 00:00')+(m===1?` · objetivo ${r[2].toLocaleString('es-ES')}`:` · ${r[4]} activas`)]),{fmt:v=>Math.round(v).toLocaleString('es-ES')+(m===1?' pasos':' kcal'),colors:S.map(r=>m===1?(r[1]>=r[2]?'#22c55e':'#94a3b8'):'#f97316')})}
/* ---------- RESUMEN: entrenador personal (datos de coach.py) ---------- */
function renderRs(){const C=PL.coach;
 if(!C){$('#rs').innerHTML='<div class="card" style="margin-top:16px"><div class="empty">No hay resumen disponible.</div></div>';return}
 const li=(a,emp)=>a.length?`<div class="cl">${a.map(x=>`<div><div class="e">${x[0]}</div><div><b>${x[1]}</b><span>${x[2]}</span></div></div>`).join('')}</div>`:`<div class="sm">${emp}</div>`;
 $('#rs').innerHTML=`<div class="grid">`+
  `<div class="card c12" style="border-left:4px solid ${C.verdict[0]}"><h2>Tu entrenador · análisis del ${fD(C.date+' 00:00')}</h2><div class="cv"><i style="background:${C.verdict[0]}"></i><b>${C.verdict[1]}</b></div><p class="cmsg">${C.msg}</p></div>`+
  `<div class="card c12"><h2>Números clave</h2><div class="ckp">${C.kpi.map(k=>`<div><b>${k[0]}</b><span>${k[1]}</span></div>`).join('')}</div></div>`+
  `<div class="card c7"><h2>Prioridades de esta semana</h2>${li(C.actions,'Sin plan para esta semana.')}</div>`+
  `<div class="card c5"><h2>Volumen semanal · real vs plan</h2><div id="cvol"></div><div class="sm" style="margin-top:6px"><span style="color:var(--ac)">■</span> real · <span style="color:#94a3b8">■</span> plan · <span style="color:#cbd5e1">■</span> semana en curso (plan)</div></div>`+
  `<div class="card c6 cg2"><h2><span><b>✓</b> Lo que va bien</span></h2>${li(C.good,'Aún no hay suficientes datos.')}</div>`+
  `<div class="card c6 cw2"><h2><span><b>!</b> A vigilar</span></h2>${li(C.watch,'Nada importante que corregir. ¡Sigue así!')}</div>`+
  (C.info.length?`<div class="card c12"><h2>Notas</h2>${li(C.info,'')}</div>`:'')+
  `</div><div class="sm" style="margin-top:12px">Orientación automática a partir de tus datos de Garmin y del plan. No sustituye a un entrenador ni a un médico.</div>`;
 // semana en curso: barra del plan en gris claro hasta que lo hecho la supere
 const ci=C.vol.findIndex(v=>v[1]==null)-1,useP=(v,i)=>v[1]==null||(i===ci&&v[2]!=null&&v[1]<v[2]);
 bars($('#cvol'),C.vol.map((v,i)=>[v[0],useP(v,i)?(v[2]??0):v[1],v[0].slice(8)+'/'+v[0].slice(5,7),'Semana del '+fD(v[0]+' 00:00')+(v[1]!=null?` · hecho ${v[1]} km`:'')+(v[2]!=null?` · plan ${v[2]} km`:'')]),
  {fmt:v=>Math.round(v)+' km',h:170,colors:C.vol.map((v,i)=>i===ci&&useP(v,i)?'#cbd5e1':v[1]!=null?'var(--ac)':'#94a3b8')})}
/* ---------- HOY: recuperación ---------- */
// PL.health: [fecha, sueño h, puntuación, profundo h, REM h, VFC noche, VFC 7d, estado VFC, banda baja, banda alta, FC reposo, BB al despertar, BB máx, BB mín, estrés]
const HV={BALANCED:'equilibrada',UNBALANCED:'desequilibrada',LOW:'baja',POOR:'muy baja'};
const fH=h=>h==null?'–':Math.floor(h)+' h '+pad(Math.round(h%1*60)%60);
const avgI=(a,i)=>{const v=a.map(r=>r[i]).filter(x=>x!=null);return v.length?v.reduce((x,y)=>x+y,0)/v.length:null};
const fdS=d=>new Date(d+'T00:00').toLocaleDateString('es',{weekday:'short',day:'numeric',month:'short'});
function recovery(){
 const H=PL.health||[];if(!H.length)return '';
 const today=iso(new Date()),ayer=iso(new Date(Date.now()-864e5));
 const t=H.find(r=>r[0]===today)||H.at(-1),y=H.find(r=>r[0]===ayer);
 const lastS=[...H].reverse().find(r=>r[1]!=null),lastV=[...H].reverse().find(r=>r[5]!=null);
 const fresh=r=>r&&r[0]>=ayer;
 const prev7=H.filter(r=>r[0]<t[0]).slice(-7),rhr7=avgI(prev7,10),sl7=avgI(H.filter(r=>r[1]!=null).slice(-8,-1),1);
 // Señales de que conviene rebajar
 const sig=[];
 if(fresh(lastS)){if(lastS[2]!=null&&lastS[2]<60)sig.push(`sueño flojo (${lastS[2]}/100)`);else if(lastS[1]<6)sig.push('menos de 6 h de sueño')}
 if(fresh(lastV)&&lastV[8]&&lastV[5]<lastV[8])sig.push('VFC por debajo de tu rango');
 if(t[10]&&rhr7&&t[10]>=rhr7+4)sig.push(`pulso en reposo alto (+${Math.round(t[10]-rhr7)} ppm)`);
 if(t[11]!=null&&t[11]<50)sig.push(`Body Battery bajo al despertar (${t[11]})`);
 const noNight=!fresh(lastS)&&!fresh(lastV),lvl=Math.min(2,sig.length);
 const L=[['#16a34a','Adelante con lo previsto','Las señales de recuperación están bien.'],['#d97706','Hazlo, pero sin apretar','Una señal en contra: haz la sesión controlando el esfuerzo.'],['#dc2626','Rebaja: suave o descanso','Varias señales en contra: cambia la sesión por algo suave o descansa.']][lvl];
 const cmp=(v,ref,u,goodUp)=>{if(v==null||ref==null)return '';const d=Math.round((v-ref)*10)/10;if(!d)return `<small>= media 7 días</small>`;
  const g=goodUp?d>0:d<0;return `<small style="color:${g?'#16a34a':'#dc2626'}">${d>0?'+':'−'}${Math.abs(d)}${u} vs media 7 días</small>`};
 const tile=(lab,val,sub,extra='')=>`<div class="card kpi c3"><span>${lab}</span><b style="margin:4px 0 2px">${val}</b><small>${sub}</small>${extra?'<br>'+extra:''}</div>`;
 const sl=lastS?tile('Sueño · '+(fresh(lastS)?'anoche':fdS(lastS[0])),fH(lastS[1]),(lastS[2]!=null?`puntuación ${lastS[2]}/100 · `:'')+`profundo ${fH(lastS[3])} · REM ${fH(lastS[4])}`,fresh(lastS)?cmp(lastS[1],sl7,' h',true):''):'';
 const hv=lastV?tile('VFC nocturna · '+(fresh(lastV)?'anoche':fdS(lastV[0])),lastV[5]+' <small>ms</small>',`${HV[lastV[7]]||'sin estado'}${lastV[8]?` · tu rango ${lastV[8]}–${lastV[9]} ms`:''}`,lastV[6]?`<small>media 7 días: ${lastV[6]} ms</small>`:''):'';
 const rh=t[10]?tile('Pulso en reposo · hoy',t[10]+' <small>ppm</small>',rhr7?`media 7 días: ${Math.round(rhr7)} ppm`:'',cmp(t[10],rhr7,' ppm',false)):'';
 const bb=tile('Body Battery · hoy',(t[11]??t[12]??'–')+'',t[11]!=null?`al despertar · mín. ${t[13]??'–'}`:`máx. de hoy · mín. ${t[13]??'–'}`,y&&y[14]!=null?`<small>estrés medio ayer: ${y[14]}</small>`:'');
 return `<div class="grid"><div class="card c12" style="border-left:4px solid ${L[0]}"><h2>Recuperación · ¿entreno como está previsto?</h2>`+
  `<div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap"><span style="width:14px;height:14px;border-radius:50%;background:${L[0]};flex:none"></span><b style="font-size:18px">${L[1]}</b><span class="sm">${sig.length?'Motivo: '+sig.join(' · '):L[2]}</span></div>`+
  (noNight?`<div class="sm" style="margin-top:6px">⚠️ No hay datos de sueño ni VFC de anoche (¿dormiste sin el reloj?). La valoración solo usa el pulso en reposo y el Body Battery.</div>`:'')+
  `</div>${sl}${hv}${rh}${bb}`+
  `<div class="card c6"><h2>Sueño · 30 días <small style="text-transform:none;letter-spacing:0">· color = puntuación</small></h2><div id="h1"></div></div>`+
  `<div class="card c6"><h2>VFC nocturna y pulso en reposo · 30 días</h2><div id="h2"></div></div></div>`}
function recCharts(){
 const H=(PL.health||[]).slice(-30);if(!H.length||!$('#h1'))return;
 const sc=s=>s==null?'#94a3b8':s>=80?'#16a34a':s>=60?'#eab308':'#dc2626';
 bars($('#h1'),H.map(r=>[r[0],r[1]||0,r[0].slice(8)+'/'+r[0].slice(5,7),fdS(r[0])+(r[1]==null?' · sin datos':` · puntuación ${r[2]??'–'}`)]),{fmt:v=>fH(v),colors:H.map(r=>sc(r[2])),h:170});
 const el=$('#h2');line(el,H.map(r=>+new Date(r[0]+'T00:00')),[{y:H.map(r=>r[5]),color:'#0ea5e9',fmt:v=>Math.round(v)+' ms',label:'VFC'},{y:H.map(r=>r[10]),color:'#ef4444',fmt:v=>Math.round(v)+' ppm',label:'FC reposo'}],
  {W:Math.max(300,el.clientWidth||640),h:170,xfmt:v=>new Date(v).toLocaleDateString('es',{day:'numeric',month:'short'}),dots:true})}
function renderHoy(){$('#hoy').innerHTML=hero()+recovery()+daily();dailyChart();recCharts()}

/* ---------- RENDIMIENTO ---------- */
const xfY=v=>new Date(v).toLocaleDateString('es',{day:'numeric',month:'short',year:'2-digit'});
const fmM=v=>Math.floor(v)+':'+pad(Math.round(v%1*60)%60);
// punto más cercano a hace n días
const ago=(A,n)=>{const k=iso(new Date(Date.now()-n*864e5));return [...A].reverse().find(r=>r[0]<=k)||A[0]};
function vo2Card(){
 const V=PL.vo2||[];if(!V.length)return '';const a=V.at(-1),b=ago(V,90),f=V[0];
 const ch=(x,txt)=>{const d=Math.round((a[1]-x[1])*10)/10;return `<div><span style="color:${d>0?'#16a34a':d<0?'#dc2626':'var(--mut)'};font-weight:600">${d>0?'+':d<0?'−':'='}${d?Math.abs(d):''}</span> <span class="sm">${txt} (${fD(x[0]+' 00:00')})</span></div>`};
 return `<div class="card c6" style="border-top:3px solid #0ea5e9"><h2>VO2 max · carrera</h2><div style="font-size:30px;font-weight:700">${a[1]}</div>${ch(b,'en 3 meses')}${ch(f,'en un año')}<div id="vo" style="margin-top:8px"></div></div>`}
function predCard(){
 const P=PL.pred||[];if(!P.length)return '';const a=P.at(-1),b=ago(P,90),f=P[0];
 const DS=[['5K',1,5000],['10K',2,10000],['Media',3,21097.5],['Maratón',4,42195]];
 const ch=(x,i)=>{if(!x||x===a||!x[i])return '–';const d=a[i]-x[i];return `<span style="color:${d<0?'#16a34a':d>0?'#dc2626':'var(--mut)'}">${d<0?'−':d>0?'+':''}${fT(Math.abs(d))}</span>`};
 return `<div class="card c6" style="border-top:3px solid #6366f1"><h2>Predicción de carrera · Garmin</h2><div class="tw" style="max-height:none"><table><thead><tr><th>Distancia</th><th>Tiempo</th><th>Ritmo</th><th>vs 3 meses</th><th>vs 1 año</th></tr></thead><tbody>`+
  DS.map(([n,i,m])=>`<tr><td><b>${n}</b></td><td><b>${a[i]?fT(a[i]):'–'}</b></td><td>${a[i]?fP(m/a[i])+' /km':'–'}</td><td>${ch(b,i)}</td><td>${ch(f,i)}</td></tr>`).join('')+
  `</tbody></table></div><div class="sm" style="margin-top:8px">Actualizada el ${fD(a[0]+' 00:00')}. Objetivo del plan para la media: 2:05–2:10. Garmin tiende a ser optimista: tómalo como techo, no como ritmo de carrera.</div><div class="sm" style="margin-top:8px">Evolución de la predicción de la media:</div><div id="pr" style="margin-top:8px"></div></div>`}
function renderRd(){
 const runs=D.filter(r=>RUN(r.type)&&r.distance>0);
 const longest=runs.reduce((m,r)=>r.distance>(m?.distance||0)?r:m,null);
 const best=runs.filter(r=>r.distance>=5000).reduce((m,r)=>r.averageSpeed>(m?.averageSpeed||0)?r:m,null);
 const mxBy=k=>D.reduce((a,r)=>(r[k]||0)>(a?.[k]||0)?r:a,null);
 const me=mxBy('elevationGain'),mc=mxBy('calories'),mv=mxBy('vO2MaxValue');
 let h=ltCard()+'<div class="grid">'+vo2Card()+predCard()+
  `<div class="card c4"><h2>Ritmo en carrera <small style="text-transform:none;letter-spacing:0">· media móvil 5</small></h2><div id="g4"></div></div>`+
  `<div class="card c4"><h2>FC media en carrera</h2><div id="g5"></div></div>`+
  `<div class="card c4"><h2>Eficiencia <small style="text-transform:none;letter-spacing:0">· metros por latido</small></h2><div id="g6"></div><div class="sm">Más metros por latido = vas más rápido con el mismo pulso.</div></div>`+
  `<div class="card c12"><h2>Mejores marcas <small style="text-transform:none;letter-spacing:0">· ≈ = estimado proporcional (carrera algo más larga)</small></h2><div id="pb"></div>`+
  `<div class="kp" style="margin-bottom:0">${[longest&&['Carrera más larga',(longest.distance/1000).toFixed(2)+' km',longest],best&&['Mejor ritmo ≥5 km',fP(best.averageSpeed)+' /km',best],
   me&&['Mayor desnivel',Math.round(me.elevationGain)+' m',me],mc&&['Más calorías',Math.round(mc.calories)+' kcal',mc],mv?.vO2MaxValue&&['Mejor VO2 max',mv.vO2MaxValue,mv]]
   .filter(Boolean).map(x=>`<div style="cursor:pointer" onclick="openAct(${x[2].activityId})"><b>${x[1]}</b><span>${x[0]} · ${fD(x[2].startTimeLocal)}</span></div>`).join('')}</div></div></div>`;
 $('#rd').innerHTML=h;ltCharts();
 const cw=id=>Math.max(260,$(id)?.clientWidth||320);
 const V=PL.vo2||[];if(V.length&&$('#vo'))line($('#vo'),V.map(r=>+new Date(r[0]+'T00:00')),[{y:V.map(r=>r[1]),color:'#0ea5e9',fmt:v=>v.toFixed(1),label:'VO2 max'}],{W:cw('#vo'),h:140,xfmt:xfY,dots:true});
 const P=PL.pred||[];if(P.length>1&&$('#pr'))line($('#pr'),P.map(r=>+new Date(r[0]+'T00:00')),[{y:P.map(r=>r[3]&&r[3]/60),color:'#6366f1',fmt:v=>fT(v*60),label:'Media maratón'}],{W:cw('#pr'),h:140,invert:true,xfmt:xfY,dots:true});
 // ritmo, FC y eficiencia
 const rr=[...runs].reverse().filter(r=>r.averageSpeed>0),ma=(a,i)=>{const w=a.slice(Math.max(0,i-4),i+1).filter(x=>x!=null);return w.length?w.reduce((x,y)=>x+y,0)/w.length:null};
 const rx=rr.map(r=>+new Date(r.startTimeLocal.replace(' ','T'))),pv=rr.map(r=>1000/r.averageSpeed/60),xf=v=>new Date(v).toLocaleDateString('es',{day:'numeric',month:'short'});
 line($('#g4'),rx,[{y:pv,color:'#f9731655',fmt:fmM,label:'Ritmo'},{y:pv.map((_,i)=>ma(pv,i)),color:'#f97316',fmt:fmM,label:'Media móvil'}],{W:cw('#g4'),h:160,invert:true,xfmt:xf});
 const hr=rr.map(r=>r.averageHR);line($('#g5'),rx,[{y:hr,color:'#ef4444',fmt:v=>Math.round(v)+' ppm',label:'FC media'}],{W:cw('#g5'),h:160,xfmt:xf});
 const ef=rr.map(r=>r.averageHR?r.averageSpeed*60/r.averageHR:null);
 line($('#g6'),rx,[{y:ef,color:'#16a34a55',fmt:v=>v.toFixed(2)+' m',label:'Metros/latido'},{y:ef.map((_,i)=>ma(ef,i)),color:'#16a34a',fmt:v=>v.toFixed(2)+' m',label:'Media móvil'}],{W:cw('#g6'),h:160,xfmt:xf});
 // mejores marcas
 const PB=[['1 km',1000,0],['1 milla',1609,1],['5 km',5000,2],['10 km',10000],['15 km',15000],['Media maratón',21097],['Maratón',42195]].map(([n,m,i])=>{
  const L=[];runs.forEach(r=>{let t=null,ap=false;
   if(i!==undefined&&r.fs[i])t=r.fs[i];
   else if(i===undefined&&r.distance>=m&&r.distance<=m*1.08){t=r.duration*m/r.distance;ap=r.distance>m*1.002}
   if(t)L.push({t,r,ap})});
  L.sort((a,b)=>a.t-b.t);return[n,m,L.slice(0,10)]}).filter(x=>x[2].length);
 if(!PB.some(p=>p[0]===st.pbd))st.pbd=PB[0]?.[0];
 const cur=PB.find(p=>p[0]===st.pbd);
 $('#pb').innerHTML=`<div class="chips" style="padding:0 0 10px">${PB.map(p=>`<button class="chip ${p[0]===st.pbd?'on':''}" data-d="${p[0]}">${p[0]} <em>${p[2][0].ap?'≈ ':''}${fT(p[2][0].t)}</em></button>`).join('')}</div>`+
  (cur?`<div class="tw"><table><thead><tr><th>#</th><th>Tiempo</th><th>Ritmo</th><th>Fecha</th><th style="text-align:left">Carrera</th><th>Distancia</th></tr></thead><tbody>${cur[2].map((e,i)=>`<tr style="cursor:pointer" onclick="openAct(${e.r.activityId})"><td>${['🥇','🥈','🥉'][i]||i+1}</td><td><b>${e.ap?'≈ ':''}${fT(e.t)}</b></td><td>${fP(cur[1]/e.t)} /km</td><td>${fD(e.r.startTimeLocal)}</td><td style="text-align:left;max-width:260px;overflow:hidden;text-overflow:ellipsis">${e.r.activityName||''}</td><td>${(e.r.distance/1000).toFixed(2)} km</td></tr>`).join('')}</tbody></table></div>`:'<div class="empty">Sin carreras</div>');
 document.querySelectorAll('#pb .chip').forEach(b=>b.onclick=()=>{st.pbd=b.dataset.d;renderRd()});
}

/* ---------- ENTRENAMIENTOS ---------- */
function renderLs(){
 const R0=filt(),runs=R0.filter(r=>RUN(r.type)&&r.distance>0);
 const km=R0.reduce((a,r)=>a+(r.distance||0),0)/1000,hs=R0.reduce((a,r)=>a+(r.duration||0),0)/3600,cal=R0.reduce((a,r)=>a+(r.calories||0),0);
 const rk=runs.reduce((a,r)=>a+r.distance,0),rt=runs.reduce((a,r)=>a+r.duration,0),days=new Set(R0.map(r=>dayKey(r.startTimeLocal))).size;
 const K=(b,l,s='')=>`<div class="card kpi c3"><b>${b}</b><span>${l}</span>${s?`<br><small>${s}</small>`:''}</div>`;
 const so={date:(a,b)=>b.startTimeLocal.localeCompare(a.startTimeLocal),dist:(a,b)=>(b.distance||0)-(a.distance||0),dur:(a,b)=>(b.duration||0)-(a.duration||0),cal:(a,b)=>(b.calories||0)-(a.calories||0)};
 $('#ls').innerHTML=`<div class="grid">`+K(R0.length,'Entrenamientos',days+' días activos')+K(km.toFixed(0)+' km','Distancia total')+K(hs.toFixed(1)+' h','Tiempo total',Math.round(cal).toLocaleString('es')+' kcal')+K(rk?fP(rk/rt)+' /km':'–','Ritmo medio carrera',runs.length+' carreras')+
  `<div class="card c8"><h2>Volumen semanal <span class="seg" id="met"><button data-m="km" class="${st.met=='km'?'on':''}">km</button><button data-m="h" class="${st.met=='h'?'on':''}">horas</button><button data-m="n" class="${st.met=='n'?'on':''}">sesiones</button></span></h2><div id="g1"></div></div>`+
  `<div class="card c4"><h2>Por tipo (tiempo)</h2><div id="g2"></div></div>`+
  `<div class="card c12"><h2>Calendario de actividad</h2><div id="g3"></div></div></div>`+
  `<div class="tools"><input id="q" placeholder="Buscar por nombre, tipo o lugar…" value="${st.q}"><select id="so"><option value="date">Más recientes</option><option value="dist">Mayor distancia</option><option value="dur">Mayor duración</option><option value="cal">Más calorías</option></select></div><div class="list" id="lst"></div>`;
 const list=()=>{let L=R0;const q=st.q.toLowerCase();if(q)L=L.filter(r=>((r.activityName||'')+ti(r.type)[0]+(r.locationName||'')).toLowerCase().includes(q));L=[...L].sort(so[st.sort]);
  $('#lst').innerHTML=L.map(r=>{const t=ti(r.type),run=RUN(r.type);
  return `<div class="act" onclick="openAct(${r.activityId})"><div class="ic" style="background:${t[2]}22">${t[1]}</div><div style="min-width:0"><div class="n">${r.activityName||t[0]}</div><div class="s">${fD(r.startTimeLocal)} · ${r.startTimeLocal.slice(11,16)} · ${t[0]}</div></div><div class="m">${r.distance>0?`<div><b>${(r.distance/1000).toFixed(2)}</b><span>km</span></div>`:''}<div><b>${fT(r.duration)}</b><span>tiempo</span></div>${run?`<div><b>${fP(r.averageSpeed)}</b><span>/km</span></div>`:''}${r.averageHR?`<div><b>${Math.round(r.averageHR)}</b><span>bpm</span></div>`:''}</div></div>`}).join('')||'<div class="empty">Nada que mostrar</div>'};
 list();
 $('#so').value=st.sort;$('#so').onchange=e=>{st.sort=e.target.value;list()};
 $('#q').oninput=e=>{st.q=e.target.value;list()};
 // semanal
 const W={};R0.forEach(r=>{const w=wkOf(r.startTimeLocal);W[w]=(W[w]||0)+(st.met=='km'?(r.distance||0)/1000:st.met=='h'?(r.duration||0)/3600:1)});
 const wf={km:v=>Math.round(v*10)/10+' km',h:v=>Math.round(v*10)/10+' h',n:v=>Math.round(v)};
 bars($('#g1'),Object.entries(W).sort().map(([k,v])=>[k,v,k.slice(5).split('-').reverse().join('/'),'Semana del '+fD(k+' 00:00')]),{fmt:wf[st.met]});
 document.querySelectorAll('#met button').forEach(b=>b.onclick=()=>{st.met=b.dataset.m;renderLs()});
 // tipos
 const C={};R0.forEach(r=>C[r.type]=(C[r.type]||0)+(r.duration||0));
 const ce=Object.entries(C).sort((a,b)=>b[1]-a[1]),tot=ce.reduce((a,c)=>a+c[1],0)||1;
 $('#g2').innerHTML=ce.map(([t,v])=>`<div style="margin:7px 0"><div style="display:flex;justify-content:space-between"><span>${ti(t)[1]} ${ti(t)[0]}</span><span style="color:var(--mut)">${(v/3600).toFixed(1)} h · ${Math.round(v/tot*100)}%</span></div><div style="height:7px;border-radius:4px;background:var(--bd);margin-top:3px"><div style="height:7px;border-radius:4px;width:${v/tot*100}%;background:${ti(t)[2]}"></div></div></div>`).join('')||'<div class="empty">Sin datos</div>';
 // calendario
 const mp={};R0.forEach(r=>{const k=dayKey(r.startTimeLocal);mp[k]=(mp[k]||0)+(r.duration||0)/60});
 const all=D.map(r=>dayKey(r.startTimeLocal)).sort(),end=new Date(),a0=new Date((st.range?cutoff():all[0])+'T00:00');
 a0.setDate(a0.getDate()-((a0.getDay()+6)%7));
 const nw=Math.ceil((end-a0)/(7*864e5))+1,cs=Math.min(16,Math.floor(1080/nw)),gp=3;let s=`<svg viewBox="0 0 ${nw*(cs+gp)+24} ${7*(cs+gp)+16}">`;
 ['L','','X','','V','','D'].forEach((l,i)=>s+=`<text x="0" y="${i*(cs+gp)+cs-3}">${l}</text>`);
 for(let w=0;w<nw;w++)for(let d=0;d<7;d++){const x=new Date(a0);x.setDate(x.getDate()+w*7+d);if(x>end)continue;const k=iso(x),m=mp[k]||0;
  const o=m?Math.min(1,.25+m/90*.75):0;s+=`<rect data-k="${k}" data-m="${Math.round(m)}" x="${24+w*(cs+gp)}" y="${d*(cs+gp)}" width="${cs}" height="${cs}" rx="3" fill="${m?'var(--ac)':'var(--bd)'}" opacity="${m?o:.5}"/>`}
 $('#g3').innerHTML=s+'</svg>';
 $('#g3').querySelectorAll('rect').forEach(r=>{r.onmousemove=e=>tipOn(e,`<b>${fD(r.dataset.k+' 00:00')}</b><br>${r.dataset.m>0?r.dataset.m+' min de actividad':'Descanso'}`);r.onmouseleave=tipOff;
  if(+r.dataset.m)r.onclick=()=>{const f=D.find(x=>dayKey(x.startTimeLocal)==r.dataset.k);f&&openAct(f.activityId)}});
}

/* ---------- DETALLE ---------- */
function openAct(id){
 const r=D.find(x=>x.activityId==id),d=X[id]||{},run=RUN(r.type),t=ti(r.type);
 const kp=[[r.distance>0&&(r.distance/1000).toFixed(2)+' km','Distancia'],[fT(r.duration),'Tiempo'],[run&&fP(r.averageSpeed)+' /km','Ritmo medio'],[r.averageHR&&Math.round(r.averageHR)+' / '+Math.round(r.maxHR),'FC media / máx'],[r.calories&&Math.round(r.calories),'Kcal'],[r.elevationGain>0&&Math.round(r.elevationGain)+' m','Desnivel +'],[r.aerobicTrainingEffect&&r.aerobicTrainingEffect.toFixed(1),'Efecto aeróbico'],[r.activityTrainingLoad&&Math.round(r.activityTrainingLoad),'Carga'],[r.vO2MaxValue,'VO2 max']].filter(x=>x[0]);
 let h=`<button class="back" onclick="closeAct()">← Volver</button><div style="display:flex;gap:12px;align-items:center;margin:14px 0 2px"><div class="ic" style="background:${t[2]}22">${t[1]}</div><div><h1 style="font-size:20px">${r.activityName||t[0]}</h1><div style="color:var(--mut)">${fD(r.startTimeLocal)} · ${r.startTimeLocal.slice(11,16)} · ${t[0]}${r.locationName?' · '+r.locationName:''}${d.wx?` · ${d.wx[0]}°C, ${d.wx[1]}% hum., viento ${d.wx[2]}`:''}</div></div></div>`;
 h+=`<div class="kp">${kp.map(x=>`<div><b>${x[0]}</b><span>${x[1]}</span></div>`).join('')}</div>`;
 if(d.zones?.length){const tot=d.zones.reduce((a,z)=>a+z[1],0)||1,cs=['#94a3b8','#3b82f6','#22c55e','#f59e0b','#ef4444'];
  h+=`<div class="card" style="margin-bottom:12px"><h2>Zonas de frecuencia cardíaca</h2><div class="zb">${d.zones.map(z=>`<i style="width:${z[1]/tot*100}%;background:${cs[z[0]-1]}"></i>`).join('')}</div><div class="zl">${d.zones.map(z=>`<span><span style="color:${cs[z[0]-1]}">●</span> Z${z[0]} · ${fT(z[1])} (${Math.round(z[1]/tot*100)}%)</span>`).join('')}</div></div>`}
 const s=d.s;if(s?.t){h+='<div class="card" style="margin-bottom:12px"><h2>Evolución</h2>';const ids=[];
  const add=(k,title)=>{ids.push([k,title]);h+=`<div style="color:var(--mut);font-size:12px;margin-top:6px">${title}</div><div id="dg_${k}"></div>`};
  if(s.hr)add('hr','Frecuencia cardíaca');if(s.sp&&run)add('sp','Ritmo (min/km)');if(s.el)add('el','Altitud (m)');if(s.cad&&run)add('cad','Cadencia');if(s.pw&&run)add('pw','Potencia (W)');
  h+='</div>';$('#drc').innerHTML=h;
  const xf=v=>fT(v),cfg={hr:['#ef4444',v=>Math.round(v)+' bpm','FC'],sp:['#f97316',v=>fP(v),'Ritmo'],el:['#16a34a',v=>Math.round(v)+' m','Altitud'],cad:['#8b5cf6',v=>Math.round(v)+' ppm','Cadencia'],pw:['#0891b2',v=>Math.round(v)+' W','Potencia']};
  ids.forEach(([k])=>{let y=s[k];if(k==='sp')y=y.map(v=>v>0.8?v:null);line($('#dg_'+k),s.t,[{y,color:cfg[k][0],fmt:cfg[k][1],label:cfg[k][2]}],{h:120,xfmt:xf,invert:false})})}
 else $('#drc').innerHTML=h;
 let h2='';
 if(d.laps?.length>1&&r.distance>0){const mx=Math.max(...d.laps.map(l=>l[4]||0)),mn=Math.min(...d.laps.filter(l=>l[4]>0.5).map(l=>l[4]));
  h2+=`<div class="card" style="margin-bottom:12px"><h2>Vueltas</h2><div class="tw"><table><thead><tr><th>#</th><th>Km</th><th>Tiempo</th><th>Ritmo</th><th>FC</th><th>Máx</th><th>Desn+</th><th>Cad</th><th>W</th></tr></thead><tbody>${d.laps.map((l,i)=>`<tr><td>${i+1}</td><td>${(l[0]/1000).toFixed(2)}</td><td>${fT(l[1])}</td><td>${fP(l[4])}<span class="pb" style="width:${l[4]>0.5?20+60*(l[4]-mn)/((mx-mn)||1):0}px"></span></td><td>${l[2]??'–'}</td><td>${l[3]??'–'}</td><td>${l[5]??'–'}</td><td>${l[6]||'–'}</td><td>${l[7]||'–'}</td></tr>`).join('')}</tbody></table></div></div>`}
 if(d.sets?.length){h2+=`<div class="card"><h2>Series</h2><div class="tw"><table><thead><tr><th>#</th><th>Ejercicio</th><th>Reps</th><th>Peso</th><th>Tiempo</th></tr></thead><tbody>${d.sets.map((x,i)=>`<tr><td>${i+1}</td><td style="text-align:left">${(x[0]||'–').replace(/_/g,' ').toLowerCase()}</td><td>${x[1]??'–'}</td><td>${x[2]?Math.round(x[2]/10)/100+' kg':'–'}</td><td>${fT(x[3])}</td></tr>`).join('')}</tbody></table></div></div>`}
 $('#drc').insertAdjacentHTML('beforeend',h2);
 $('#dr').style.display='block';$('#drc').scrollTop=0;document.body.style.overflow='hidden'}
function closeAct(){$('#dr').style.display='none';document.body.style.overflow='';tipOff()}
$('#dr').onclick=e=>{if(e.target.id==='dr')closeAct()};addEventListener('keydown',e=>{if(e.key==='Escape')closeAct()});

/* ---------- control ---------- */
/* ---------- PLAN ---------- */
const MACRO=[['2026-11-16','2026-12-13','Carreras de 10K'],['2026-12-14','2027-01-17','Base'],['2027-01-18','2027-03-21','Específica'],['2027-03-22','2027-04-04','Puesta a punto'],['2027-04-05','2027-04-18','Recuperación']];
const macro=k=>(MACRO.find(m=>k>=m[0]&&k<=m[1])||['','',''])[2];
const wkTag=w=>['Descarga','Recuperación'].includes(w[2])?' · semana de '+w[2].toLowerCase():w[7]?' · semana de carrera':'';
const PL=JSON.parse(pj.textContent);
const PH={'Puesta a punto':'#0ea5e9','Recuperación':'#14b8a6','Afinado':'#8b5cf6','Base':'#22c55e','Descarga':'#94a3b8','Específica':'#f97316','Carrera':'#ef4444'};
// Cumplimiento semanal: km previstos frente a hechos, sesión clave, larga, carrera y sesiones del plan hechas
function compliance(today,A){
 const M=dayPlan(),byDay={};D.forEach(r=>{(byDay[dayKey(r.startTimeLocal)]=byDay[dayKey(r.startTimeLocal)]||[]).push(r)});
 const ok='<span style="color:#16a34a;font-weight:600">✓</span>',ko='<span style="color:#dc2626;font-weight:600">✗</span>',na='<span class="sm">–</span>';
 const rows=PL.weeks.filter(w=>w[1]<=today).reverse().map(w=>{
  const ds=[...Array(7)].map((_,i)=>{const x=new Date(w[1]+'T00:00');x.setDate(x.getDate()+i);return iso(x)});
  const live=ds[6]>=today;let pk=0,plan=0,done=0,q=null,l=null,rc=null;
  ds.forEach(k=>{const p=M[k];if(!p)return;pk+=p.km||0;const acts=byDay[k]||[],runs=acts.filter(r=>RUN(r.type));
   const past=k<today||acts.length;
   if(!['rest','x'].includes(p.t)&&past){plan++;if(acts.length)done++}
   if(p.t==='q'&&past)q=runs.length?ok:ko;
   if(p.t==='l'&&past){const mx=Math.max(0,...runs.map(r=>r.distance/1000));l=mx>=p.km*.85?ok+` <span class="sm">${mx.toFixed(1)}/${p.km} km</span>`:(mx?`<span style="color:#d97706">${mx.toFixed(1)}/${p.km} km</span>`:ko)}
   if(p.t==='r'&&past){const r=runs.sort((a,b)=>b.distance-a.distance)[0];rc=r?ok+` <span class="sm">${fT(r.duration)}</span>`:ko}});
  const ak=A[w[1]]||0,pct=pk?Math.round(ak/pk*100):0,col=pct>=90?'#16a34a':pct>=70?'#d97706':'#dc2626';
  return `<tr${live?' style="background:var(--bg)"':''}><td><b>${w[0]}</b> <span class="sm">${fdS(w[1])}${live?' · en curso':''}</span></td><td style="text-align:left">${w[2]}</td>`+
   `<td style="text-align:left"><span style="display:inline-block;width:60px;height:6px;border-radius:3px;background:var(--bd);vertical-align:middle;margin-right:6px"><i style="display:block;height:6px;border-radius:3px;width:${Math.min(100,pct)}%;background:${col}"></i></span>${ak.toFixed(1)} / ${pk} km <span class="sm">(${pct}%)</span></td>`+
   `<td>${q??na}</td><td>${l??na}</td><td>${rc??na}</td><td>${plan?`${done}/${plan}`:'–'}</td></tr>`}).join('');
 return `<div class="card c12"><h2>Cumplimiento del plan</h2>${rows?`<div class="tw" style="max-height:none"><table><thead><tr><th>Semana</th><th style="text-align:left">Fase</th><th style="text-align:left">Km de carrera (hecho / previsto)</th><th>Sesión clave</th><th>Larga</th><th>Carrera</th><th>Días con entreno</th></tr></thead><tbody>${rows}</tbody></table></div><div class="sm" style="margin-top:8px">Sesión clave = el miércoles se corrió. Larga ✓ si llegaste al 85 % de lo previsto. «Días con entreno» cuenta los días del plan (sin descansos ni libres) en los que hubo actividad.</div>`:'<div class="empty">El plan aún no ha empezado</div>'}</div>`}
function renderPl(){
 const today=iso(new Date()),A={};
 if(!st.pm){const t=today.slice(0,7);st.pm=t<'2026-11'?'2026-11':t>'2027-04'?'2027-04':t}
 D.filter(r=>RUN(r.type)).forEach(r=>{const w=wkOf(r.startTimeLocal);A[w]=(A[w]||0)+(r.distance||0)/1000});
 const dd=s=>Math.ceil((new Date(s+'T00:00')-new Date(today+'T00:00'))/864e5);
 const fdd=s=>new Date(s+'T00:00').toLocaleDateString('es',{day:'numeric',month:'short',year:'2-digit'});
 const half=PL.races.find(r=>r[1].startsWith('Media'));
 const up=PL.races.filter(r=>dd(r[0])>=0);
 const cw=PL.weeks.find(w=>{const e=new Date(w[1]+'T00:00');e.setDate(e.getDate()+7);return today>=w[1]&&today<iso(e)});
 const PHASES=[['16 nov–13 dic','Carreras de 10K','Zara y Alcobendas, dos 10K rápidos en bajada'],['14 dic–17 ene','Base','Volumen, fuerza y tiradas de 12–16 km'],['18 ene–21 mar','Específica','Tiradas de 17–20 km con bloques a ritmo de media · 16K y MiniTragamillas como ensayos'],['22 mar–4 abr','Puesta a punto','Menos volumen para llegar fresco a la media'],['5–18 abr','Recuperación','Descanso tras la media y Marcha contra el Cáncer (10K)']];
 let h=`<div class="grid"><div class="card c12" style="border-left:4px solid var(--ac)"><h2>Para qué es este plan</h2>
  <div style="font-size:16px;line-height:1.5;margin-bottom:12px">Preparar la <b>Media Maratón de Madrid del 4 de abril de 2027</b> con un objetivo de <b>2:05–2:10</b>, pasando antes por 4 carreras (Zara, Alcobendas, 16K Primavera y MiniTragamillas), con la Marcha contra el Cáncer después, y bajando a <b>menos de 70 kg</b>, combinando la carrera con entrenamiento funcional y Pilates.</div>
  <div style="display:grid;gap:8px;grid-template-columns:repeat(auto-fit,minmax(200px,1fr))">${PHASES.map((p,i)=>`<div style="background:var(--bg);border-radius:10px;padding:10px 12px"><div class="sm">${i+1}. ${p[0]}</div><b>${p[1]}</b><div class="sm" style="margin-top:2px">${p[2]}</div></div>`).join('')}</div>
  ${(()=>{if(!cw)return '';const M=dayPlan(),d0=new Date(cw[1]+'T00:00'),ds=[];let km=0;
   for(let i=0;i<7;i++){const x=new Date(d0);x.setDate(x.getDate()+i);const p=M[iso(x)];km+=p.km||0;ds.push(`<b>${['Lun','Mar','Mié','Jue','Vie','Sáb','Dom'][i]}</b> ${p.label.replace(/ 🔒/,'')}${p.km?' ('+p.km+' km)':''}`)}
   return `<div class="sm" style="margin-top:12px">Ahora estás en la <b>semana ${cw[0]}</b>, fase <b>${macro(today)}</b>, con <b>${km} km</b> de carrera previstos:<br>${ds.join(' · ')}</div>`})()}
  <div class="sm" style="margin-top:6px">Semana tipo fuera de semanas de carrera: lunes funcional · martes rodaje · miércoles series del club · jueves funcional de fuerza · viernes Pilates · sábado tirada larga · domingo libre. Pulsa cualquier día del calendario para ver qué hacer y qué comer.</div></div>
  <div class="card kpi c4"><b>${Math.max(0,dd(half[0]))} días</b><span>para la Media Maratón de Madrid</span><br><small>${fdd(half[0])}</small></div>`+
 `<div class="card c8"><h2>Próximas carreras</h2><div class="kp">${up.map(r=>`<div><b>${r[2]}${r[3]?' <small style="font-weight:400">(prov.)</small>':''}</b><span>${r[1]}<br>${fdd(r[0])} · en ${dd(r[0])} días</span></div>`).join('')}</div></div>`+
 compliance(today,A)+
 `<div class="card c12" id="cal"></div>`+
 `<div class="card c12"><h2>Ritmos de referencia <small style="text-transform:none;letter-spacing:0">· se ajustan con los resultados de Zara y Alcobendas</small></h2><div class="kp">${[['Rodaje fácil','6:45–7:15 /km'],['Larga suave','6:40–7:10 /km'],['Umbral','5:55–6:05 /km'],['Ritmo de media','6:15 /km (provisional)']].map(x=>`<div><b>${x[1]}</b><span>${x[0]}</span></div>`).join('')}</div></div>`+
 `<div class="card c12"><h2>Cuestas y bajadas: cómo y por qué</h2><div style="display:grid;gap:8px;grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">${[['⚡ Miércoles: series del club','Las publica el club cada mes. Desde diciembre están bloqueadas (🔒) hasta que me pases las del mes; entonces las pongo en el calendario y en tu Garmin.'],['⛰️ Cuestas cortas (martes)','Al final del rodaje del martes, en algunas semanas: 6–8 sprints de 10 s en cuesta, bajando andando. Fuerza y zancada sin quitar sitio a las series.'],['⬇️ Bajadas controladas','Rectas de 20–30 s en 3–4 %, 4–6 veces, al final del rodaje del martes, desde la semana 2. Alcobendas baja 115 m y Zara unos 158 m: el castigo es excéntrico en los cuádriceps. Primera exposición suave y 10 días antes de una carrera como mínimo.'],['🏋️ Fuerza excéntrica','2x/sem hasta la semana 17: step-downs, sentadilla búlgara lenta, elevaciones de gemelo excéntricas. Es lo que más protege en circuitos en bajada.'],['🎯 Objetivos realistas','Zara 10K: ~56 min saliendo a 6:00 · Alcobendas 10K: se fija tras Zara · 16K Primavera: ensayo a ~6:25 /km · MiniTragamillas: a ritmo de umbral, sin fundirte · Media de Madrid: 2:05–2:10 (se fija en marzo) · Marcha: disfrutar · Peso: <70 kg a finales de enero'],['⏱️ Carga realista','6,5–9 h por semana (ahora haces unas 7). Pico de 42 km en 3 días de carrera. En las semanas de más carga el domingo es descanso total. Si algo se resiente, lo primero que cae es el domingo libre y después el funcional del jueves; las series y la tirada larga se mantienen.'],['📅 Semana tipo','Lun funcional · Mar rodaje + rectas · Mié series del club · Jue funcional de fuerza · Vie Pilates · Sáb tirada larga (cycling en semanas de recuperación) · Dom libre: senderismo, bici o descanso total si lo necesitas. En semana de carrera: sábado activación y domingo carrera.'],['🔥 Funcional: 2 clases por semana','Prioridad fuera de la carrera: 1) DIF · 2) Pilates · 3) cycling.Lunes clase completa y jueves clase de fuerza (o rutina A/B si no hay). Martes solo si es suave (core o tren superior). Nunca miércoles ni sábado. Semanas de carrera: solo lunes suave. Recuperación: solo lunes. Lunes tras carrera: descanso. Desde el 15/03: solo tren superior y core.'],['🛣️ Largas ondulantes','Tiradas con +100–150 m en 14–21 km. La media de Madrid es más bien llana (~100–200 m según la fuente), así que las cuestas son fuerza, no especificidad.']].map(x=>`<div style="background:var(--bg);border-radius:10px;padding:10px 12px"><b>${x[0]}</b><div class="sm" style="margin-top:4px">${x[1]}</div></div>`).join('')}</div></div>`+
 '</div>';$('#pl').innerHTML=h;renderCal()}

/* ---------- qué hacer cada día ---------- */
const STR=[['Sentadilla búlgara','3x8 por pierna, bajando en 3 s'],['Step-down desde cajón','3x8 por pierna, controlado: es la bajada de las carreras'],['Peso muerto rumano','3x10'],['Gemelo excéntrico','3x12 por pierna, bajando en 3 s'],['Puente de glúteo','3x12'],['Plancha frontal y lateral','3x30–40 s']];
const ZARA=[['6:00','6:00','Castellana → Cuzco → Alberto Alcocer → Padre Damián · −13 m · giros y gente'],['5:42','11:42','Padre Damián → Paseo de la Habana · bajada'],['5:38','17:20','Castellana → Nuevos Ministerios → San Juan de la Cruz · −15 m'],['5:36','22:56','Castellana → Gregorio Marañón → Emilio Castelar · −12 m'],['5:35','28:31','Colón → Recoletos · bajada suave'],['5:34','34:05','Cibeles → Prado → Neptuno · bajada suave'],['5:30','39:35','Neptuno → Atocha → Santa María de la Cabeza · −16 m'],['5:18','44:53','Santa María de la Cabeza → Embajadores · −38 m (−3,8 %) · el más rápido'],['5:28','50:21','Embajadores → Legazpi → Chopera'],['5:32','55:53','Chopera → Yeserías · +4 m · últimos 400 m a tope']];
const RACE={
 'Zara':[['Salida','Km 1 a 6:00 aunque la bajada te empuje'],['Km 4: control','FC <165 → sigue la tabla · 165–170 → 5:40 hasta el km 7 · >170 → 5:50 (≈58:00)'],['Final','Km 8–10: lo que te quede']],
 '10K Alcobendas':[['Objetivo','Se recalibra con tu tiempo de Zara. Circuito rápido: +22 m / −115 m'],['Salida','Km 1–2 unos 10–15 s/km más lento que el objetivo'],['Centro','Ritmo objetivo estable, FC 162–168'],['Final','Km 8–10: aprieta si vas bien']],
 'Carrera de la Primavera':[['Plan','Ensayo de la media: no es para darlo todo'],['Ritmo','~6:25 /km los primeros 10 km; si vas bien, los últimos 6 km a 6:15'],['Avituallamiento','Prueba el gel/bebida que usarás en la media'],['Recorrido','Salida y meta en la Explanada del Puente del Rey (Madrid Río). Asfalto. Perfil sin publicar: si entra en Casa de Campo habrá cuestas; regula por esfuerzo']],
 'MiniTragamillas':[['Plan','10,5 km a ritmo de umbral (5:55–6:05 /km), sin fundirte'],['Terreno','Collado Villalba: ondulado, regula por esfuerzo en las cuestas']],
 'Media Maratón':[['Km 1–3','6:25 /km, entra en calor'],['Km 4–18','Ritmo objetivo (~6:15 /km, se ajustará en marzo)'],['Km 19–21','Lo que quede'],['Avituallamiento','Gel en el km 8 y 15, agua en cada puesto']],
 'Marcha':[['Plan','10 km para disfrutar, no para hacer marca'],['Ritmo','Suave, 6:45–7:15 /km o por sensaciones: es 2 semanas después de la media'],['Ojo','Si las piernas aún notan la media, ve todavía más suave']]};
const GYM={A:[['1. Sentadilla goblet o con barra','3x6–8 · descanso 2 min · bajada en 2–3 s'],['2. Peso muerto rumano','3x8 · descanso 2 min · espalda neutra, siente el isquio'],['3. Step-down excéntrico','2x8 por pierna · descanso 1 min · cajón de 20–30 cm, bajada en 3 s'],['4. Press banca o flexiones','3x8 · descanso 90 s'],['5. Remo con mancuerna','3x10 por brazo · descanso 60 s'],['6. Gemelo excéntrico en escalón','3x12 · descanso 60 s · sube con dos, baja con una en 3 s'],['7. Plancha lateral','2x30 s por lado']],
 B:[['1. Sentadilla búlgara','3x8 por pierna · descanso 90 s · mancuernas'],['2. Hip thrust','3x10 · descanso 90 s · pausa de 1 s arriba'],['3. Zancada atrás','2x8 por pierna · descanso 60 s'],['4. Press militar','3x8 · descanso 90 s'],['5. Dominadas o jalón al pecho','3x8 · descanso 90 s · con goma si hace falta'],['6. Gemelo sentado','3x15 · descanso 45 s'],['7. Pallof press','2x10 por lado · goma o polea']],
 L:[['1. Press banca o flexiones','2x8 · descanso 90 s'],['2. Remo con mancuerna','2x10 por brazo · descanso 60 s'],['3. Press militar','2x8 · descanso 90 s'],['4. Plancha frontal y lateral','2x30 s'],['5. Movilidad','10 min de cadera y tobillo']]};
const COL={end:'#f43f5e',gym:'#a855f7',rest:'#94a3b8',str:'#8b5cf6',hx:'#eab308',q:'#f97316',e:'#14b8a6',l:'#6366f1',r:'#ef4444',px:'#ec4899',bk:'#22c55e',x:'#0ea5e9'};
const ICO={end:'🫀',gym:'💪',rest:'',str:'🏋️',hx:'🔥',q:'⚡',e:'🏃',l:'🛣️',r:'🏁',px:'🧘',bk:'🚴',x:'🥾'};
function steps(p,wk){
 if(p.st)return p.st;
 if(p.t==='end')return [['Clase DIF','Performance. De las tres de hoy es la más adecuada: GAP carga mucho la pierna y 30" Day son intervalos intensos, y mañana hay series'],['Qué hacer','La clase sustituye al rodaje del martes: no corras además'],['Intensidad','Moderada (esfuerzo 6–7 sobre 10). Es la semana de Zara: mañana hay series y el domingo, la carrera'],['Si hay carrera o remo','A ritmo cómodo, sin ir a tope en los intervalos'],['Después','Comida con carbohidratos y proteína, y a dormir bien']];
 if(p.t==='gym'){const ex=GYM[p.v].map(x=>p.lite?[x[0],x[1].replace(/^3x/,'2x')]:x);
  if(p.v==='L')return [['Clase','Funcional, pero solo tren superior y core: nada de pierna ni saltos'],['Por qué','Últimas semanas antes de la media: piernas frescas'],['Si no hay clase así','Haz tú esto:'],...ex];
  return [['Clase','Elige una clase de funcional de FUERZA (sentadilla, peso muerto, empujes, tirones), no un circuito de cardio'],['Piernas','Moderado: deja 2–3 repeticiones en la recámara y pocos saltos. El sábado hay tirada larga'+(p.lite?'. Esta semana, menos volumen':'')],['Si no hay clase de fuerza','Haz la rutina '+p.v+' por tu cuenta (45–50 min):'],...ex,['Señal de alarma','Si el miércoles o el sábado notas las piernas pesadas, la semana siguiente quita esta clase']]}
 if(p.t==='px'&&p.label.includes('Zara'))return [['Pilates','Clase suave: movilidad, core y estiramientos'],['Ojo','Nada de ejercicios intensos de pierna: el domingo es Zara'],['Por qué','Llegar suelto a la carrera sin cansarte']];
 if(p.t==='px')return [['Pilates','Tu clase habitual: core, movilidad de cadera y glúteo'],['Por qué','Suelta el cuerpo antes de la tirada larga del sábado. Nada que te deje cargado']];
 if(p.t==='bk')return p.label.startsWith('DIF')?[['Prioridad','1) Una clase de DIF por la mañana, a intensidad moderada · 2) si no encaja, Pilates · 3) si no hay ninguna, cycling suave 45–60 min'],['Por qué','Semana de recuperación o descarga: no hay tirada larga, así que el sábado queda libre para el gimnasio'],['Ojo','Nada de pierna a tope: el lunes hay funcional y el miércoles series']]:[['Cycling','45–60 min suave (Z2), cadencia alta'],['Por qué','Ese día DIF no abre y no hay Pilates: aeróbico sin impacto en lugar de la tirada larga']];
 if(p.t==='hx'&&p.fv==='soft'&&p.label.includes('Endurance'))return [['Clase DIF','Endurance, a intensidad suave o moderada (esfuerzo 5–6 sobre 10)'],['Por qué','Priorizas DIF sobre Pilates, y el sábado es cycling, así que no afecta a ninguna tirada larga'],['Ojo','Ayer hiciste GAP: si tienes las piernas cargadas, mejor Pilates o descanso']];
 if(p.t==='x'&&p.label.startsWith('Caminata'))return [['Hecho','Caminaste casi 20.000 pasos: cuenta como recuperación activa'],['Rodaje','No hace falta recuperarlo: esta semana importa llegar fresco a Zara']];
 if(p.t==='x')return [['Opciones','Senderismo de 1–3 h, bici 60–90 min en Z2 o descanso total'],['Regla','Que sea suave: el lunes hay funcional y el miércoles series. Nada de clases de funcional el domingo'],['Variar','Cambia de actividad cada semana. Si estás cansado, descansa del todo']];
 if(p.t==='e'&&p.label.startsWith('Rodaje regenerativo'))return [['Rodaje','30 min muy suaves, unos 4 km a 7:15–7:45 /km'],['FC','Z1–Z2 (por debajo de 135). Si sube, camina un poco'],['Para qué','Mover las piernas y recuperar, no entrenar: si algo duele, para'],['Terreno','Llano, sin cuestas ni bajadas'],...(p.label.includes('Core')?[['Core DIF (opcional)','Solo si te apetece, después del rodaje. Nada de pierna: es el día después de Zara']]:[])];
 if(p.t==='e'&&p.label.startsWith('Activación opcional'))return [['Rodaje','3 km muy lentos, más despacio que tu rodaje normal (7:15 /km o más)'],['Rectas','Opcional: 3 x 15 s suaves al final, solo para soltar'],['Si no te apetece','Descansa: no pasa nada'],['Mañana','Zara: deja preparados dorsal, ropa y desayuno']];
 if(p.t==='e'&&p.label.startsWith('Activación'))return [['Rodaje','15–20 min muy suave'],['Rectas','4 x 20 s progresivas'],['Mañana','Carrera: deja preparados dorsal, ropa y desayuno']];
 const [n,,ph,km,lg,key,hill]=wk,light=[1,4,8,13,18].includes(n);
 if(p.t==='q'){const d=PL.detail[n]||[];
  if(p.locked)return [['Sesión del club','Pendiente: el club la publica al principio de cada mes. Cuando la tengas, pásamela y la pongo aquí y en tu Garmin']];
  return d.length?d:[['Sesión',p.label]]}
 if(p.t==='e'){const s=[['Rodaje',`${p.km} km a 6:45–7:15 /km, ritmo conversacional`],['FC','Z2 (117–135). Si sube, ve más lento: manda la FC, no el ritmo']];
  if(p.label.includes('rectas'))s.push(['Rectas',(hill.match(/Mar: ([^.]+)/)||[])[1]||'4–6 rectas de 20 s en llano, recuperando andando']);
  if(p.label.includes('fuerza'))s.push(['Fuerza','Tras el rodaje, 15 min: gemelo excéntrico, puente de glúteo y plancha']);
  if(p.label.startsWith('Rodaje fácil + rectas')&&![0,1,3,4,8,12,13,15,17,18,19,20,21].includes(p.w))s.push(['Funcional (opcional)','Solo si es suave: core, tren superior o movilidad, 30–40 min. Nada de pierna ni saltos: mañana hay series']);return s}
 if(p.t==='l'){const s=[['Tirada larga',`${p.km} km a 6:40–7:10 /km`]],m=hill.match(/(\d+) km a ritmo de media/),e=hill.match(/\+(\d+) m/);
  if(m)s.push(['Bloque final',`Últimos ${m[1]} km a ritmo de media (~6:15 /km)`]);
  if(e)s.push(['Terreno',`Recorrido ondulado, unos +${e[1]} m`]);if(/bajada controlada/.test(hill))s.push(['Terreno','Con bajadas: zancada corta y rápida, sin frenar con el talón']);
  if(p.km>=16)s.push(['Hidratación','Agua y un gel a partir de 1 h 15 min']);return s}
 if(p.t==='hx'&&p.fv==='strong19')return [['Clase DIF','Strong: fuerza'],['Por qué vale','Faltan 3 días para Zara: una sesión de fuerza moderada no te quita piernas si no te pasas'],['Intensidad','Esfuerzo 6 sobre 10. Pesos cómodos, dejando 3–4 repeticiones en la recámara'],['Piernas','Poco volumen y nada de saltos. Si la clase es muy de pierna, cambia esos ejercicios por tren superior o core'],['Mañana','Pilates suave para soltar']];
 if(p.t==='px'&&p.label.includes('Zara'))return [['Pilates','Clase suave: movilidad, core y estiramientos'],['Ojo','Nada de ejercicios intensos de pierna: el domingo es Zara'],['Por qué','Llegar suelto a la carrera sin cansarte']];
 if(p.t==='hx'){if(p.fv==='gap')return [['Clase DIF','GAP: pierna y glúteo'],['Por qué este día','Es el mejor hueco del mes para pierna: las series fueron ayer, el sábado es cycling (no hay tirada larga) y las próximas series son el miércoles 2/12'],['Intensidad','Puedes apretar (esfuerzo 7–8 sobre 10), pero sin llegar al fallo'],['Clave','Las zancadas, sentadillas y bajadas lentas son lo que te prepara para las carreras en bajada como Alcobendas'],['Después','Proteína y carbohidratos; mañana Pilates para soltar']];
  if(p.fv==='up')return [['Clase','Funcional, pero solo tren superior y core: nada de pierna ni saltos'],['Por qué','Últimas 3 semanas antes de la media: piernas frescas']];
  if(p.fv==='soft')return [['Clase','Funcional suave: técnica, movilidad o core, esfuerzo 5–6 sobre 10'],['Por qué',p.w===8?'Semana de descarga: que te sobre':'Semana de carrera: llega fresco al domingo'],['Piernas','Poca pierna y nada de saltos']];
  return [['Clase',p.label.includes('DIF')?p.label.replace('Funcional DIF: ','Clase DIF: ')+', intensidad moderada (esfuerzo 6–7 sobre 10)':'Funcional completo, intensidad moderada (esfuerzo 6–7 sobre 10)'],['Piernas','Si hay mucha pierna (zancadas, saltos, sentadillas), controla el volumen: el miércoles hay series y el jueves, funcional de fuerza'],['Carrera','Si hay tramos de carrera, a ritmo cómodo'],['Comer','Algo ligero 1–2 h antes; después, proteína y carbohidratos'],['Control','Carga de Garmin por debajo de 100. Si el miércoles tienes las piernas pesadas, pasa las series al jueves']]}
 if(p.t==='str')return [...STR.map(x=>light?[x[0],x[1].replace(/^3x/,'2x')]:x),['Esta semana',hill]];
 if(p.t==='r'){const k=Object.keys(RACE).find(k=>p.label.includes(k));return RACE[k]||[['Carrera',p.label]]}
 return [['Descanso','Día libre. Puedes caminar o estirar']]}
function openSession(k){
 const M=dayPlan(),p=M[k];if(!p)return;const wk=PL.weeks.find(x=>x[0]===p.w),S=steps(p,wk);
 const a=D.filter(r=>dayKey(r.startTimeLocal)===k);
 const col=COL[p.t],ic=ICO[p.t]||'😴';
 let h=`<button class="back" onclick="closeAct()">← Volver</button><div style="display:flex;gap:12px;align-items:center;margin:14px 0"><div class="ic" style="background:${col}22">${ic}</div><div><h1 style="font-size:20px">${p.label}</h1><div style="color:var(--mut)">${fD(k+' 00:00')}${p.km?' · '+p.km+' km':''} · Semana ${wk[0]} · ${macro(k)}${wkTag(wk)}</div></div></div>`;
 h+=`<div class="card"><h2>Qué hacer</h2>${S.map((s,i)=>`<div style="display:flex;gap:12px;padding:9px 0;${i?'border-top:1px solid var(--bd)':''}"><b style="min-width:120px;color:${col}">${s[0]}</b><span>${s[1]}</span></div>`).join('')}</div>`;
 if(p.t==='r'&&p.label.includes('Zara'))h+=`<div class="card" style="margin-top:12px"><h2>Km a km (objetivo 55:53 · cotas oficiales: salida 718 m, meta 574 m)</h2><div class="tw" style="max-height:none"><table><thead><tr><th>Km</th><th>Ritmo</th><th>Acumulado</th><th style="text-align:left">Tramo</th></tr></thead><tbody>${ZARA.map((z,i)=>`<tr><td>${i+1}</td><td>${z[0]}</td><td>${z[1]}</td><td style="text-align:left;white-space:normal">${z[2]}</td></tr>`).join('')}</tbody></table></div></div>`;
 const nd=nutDay(k,p);if(nd)h+=`<div class="card" style="margin-top:12px;border-left:4px solid ${nd.col}"><h2>Alimentación</h2>Día <b>${nd.name.toLowerCase()}</b> · ${nd.kcal} kcal · carbohidratos ${nd.hc} · proteína ~140 g${nd.why?` <span class="sm">(sin déficit: ${nd.why})</span>`:''}</div>`;
 h+=a.length?`<div class="card" style="margin-top:12px"><h2>Hecho ✓</h2>${a.map(r=>`<div style="cursor:pointer;color:var(--ac);padding:4px 0" onclick="openAct(${r.activityId})">${ti(r.type)[1]} ${r.activityName||ti(r.type)[0]} · ${r.distance>0?(r.distance/1000).toFixed(2)+' km · ':''}${fT(r.duration)} →</div>`).join('')}</div>`:'';
 $('#drc').innerHTML=h;$('#dr').style.display='block';$('#drc').scrollTop=0;document.body.style.overflow='hidden'}

/* ---------- calendario mensual ---------- */
function dayPlan(){
 const M={},races={};PL.races.forEach(r=>races[r[0]]=r);
 PL.weeks.forEach(w=>{const [n,s,ph,km,lg,key,hill,race]=w,d0=new Date(s+'T00:00');
  const day=i=>{const x=new Date(d0);x.setDate(x.getDate()+i);return iso(x)};
  // Semana tipo: Lun funcional · Mar rodaje · Mié calidad · Jue descanso · Vie Pilates · Sáb larga (o cycling) · Dom libre (o carrera)
  const rc=races[day(6)]||null,rkm=rc?parseFloat(rc[2].replace(',','.'))||0:0,bike=[1,4,8,20].includes(n);
  const rest=Math.max(0,km-(rc?rkm+3:lg)),a=Math.round(rest*.45),b=Math.round(rest)-a;
  const set=(i,o)=>{M[day(i)]={...o,w:n}};
  // Funcional: 2 clases fuertes por semana (lunes completo, jueves fuerza). Suave en carrera/descarga; nada tras carrera
  set(0,[1,4,13,16].includes(n)?{t:'rest',label:'Descanso / movilidad (vienes de carrera)'}:[17,18,19].includes(n)?{t:'hx',label:'Funcional: solo tren superior y core',km:0,fv:'up'}:[0,20,21].includes(n)?{t:'rest',label:'Descanso'}:[3,8,12,15].includes(n)?{t:'hx',label:'Funcional suave',km:0,fv:'soft'}:{t:'hx',label:'Funcional: clase completa',km:0,fv:'full'});
  set(1,{t:'e',label:'Rodaje fácil + rectas',km:a});
  // Desde diciembre, la sesión del miércoles la publica el club cada mes
  set(2,n>=2?{t:'q',label:'Club: pendiente 🔒',km:0,locked:1}:{t:'q',label:key.replace(/^Mié:\s*/,''),km:b});
  // Jueves: funcional de fuerza (rutina A/B si no hay clase). Ligero en semanas de carrera y descarga; nada tras la media
  set(3,[0,3,12,15,19].includes(n)?{t:'rest',label:'Descanso (semana de carrera)'}:[1,4,8,13,20,21].includes(n)?{t:'rest',label:'Descanso (semana de recuperación)'}:[17,18].includes(n)?{t:'gym',label:'Funcional: solo tren superior y core',km:0,v:'L'}:{t:'gym',label:'Funcional de fuerza',km:0,v:n%2?'A':'B',lite:n===16});
  set(4,{t:'px',label:'Pilates',km:0});
  set(5,rc?{t:'e',label:'Activación: rodaje corto + rectas',km:3}:bike?{t:'bk',label:'DIF, Pilates o cycling suave',km:0}:lg?{t:'l',label:'Tirada larga',km:lg}:{t:'rest',label:'Descanso'});
  // Domingo: carrera, descanso total en semanas de más carga, o actividad libre suave
  set(6,rc?{t:'r',label:rc[1],km:rkm}:[9,10,11,14,16,17].includes(n)?{t:'rest',label:'Descanso total (semana de carga)'}:{t:'x',label:'Libre: senderismo, bici o descanso',km:0});
 });
 // Cambios puntuales
 M['2026-11-16']={t:'x',label:'Caminata larga regenerativa (sin rodaje)',km:0,w:0};
 M['2026-11-17']={t:'end',label:'Funcional DIF: Performance (moderado)',km:0,w:0};
 // Clases DIF elegidas para el resto de noviembre
 M['2026-11-30']={t:'hx',label:'Funcional DIF: Fullbody',km:0,fv:'full',w:2};
 // Semana de Zara: jueves a sábado sin entrenar, como mucho activación muy suave el sábado
 M['2026-11-19']={t:'rest',label:'Descanso hasta Zara',km:0,w:0};
 M['2026-11-20']={t:'px',label:'Pilates (hecho)',km:0,w:0,st:[['Hecho','Pilates de 48 min, FC media 88: muy suave, perfecto antes de Zara']]};
 M['2026-11-21']={t:'px',label:'Yoga (hecho)',km:0,w:0,st:[['Hecho','Yoga de 24 min, FC media 88–92: suave, perfecto para soltar antes de Zara'],['Ahora','Cena de carbohidratos conocida, deja todo preparado y a dormir']]};
 // Semana después de Zara, tal y como la ha decidido el usuario
 // Adaptada el 22/11 tras Zara (55:29, FC media 141, −144 m de bajada) y con 74 kg: el lunes y el martes es cuando
 // más duelen los cuádriceps tras una bajada, y había 5 días seguidos de clase/series. Se quita carga de pierna al principio
 // y el viernes vuelve a ser Pilates. Empieza el déficit (día duro/medio/suave según la sesión).
 M['2026-11-23']={t:'hx',label:'Strong (fuerza) + Spinning suave',km:0,w:1,st:[['Strong','Clase de fuerza al 70 %: sin saltos y sin pesos máximos. Piernas con poco peso; más core y tren superior'],['Después: Spinning','40–45 min suave, cadencia alta, FC en Z1–Z2 (< 130). Si hay sprints o subidas, hazlos con poca resistencia'],['Al final','10 min de movilidad de cadera, cuádriceps y gemelos'],['Por qué','Día después de Zara: los cuádriceps vienen cargados por los 144 m de bajada. Objetivo: soltar, no sumar carga'],['Si las piernas duelen','Recorta el Strong y quédate con el Spinning y la movilidad'],['Ojo','Mañana hay DIF Fullbody y el miércoles 5x1000: llega con las piernas sueltas']]};
 M['2026-11-24']={t:'hx',label:'DIF Fullbody (piernas suaves)',km:0,w:1,st:[['Clase DIF','Fullbody a intensidad moderada (6 sobre 10)'],['Piernas','Sin saltos ni sentadillas pesadas: cambia los ejercicios de pierna por core o tren superior si aún hay agujetas'],['Por qué','Mañana hay 5x1000 y quieres llegar con las piernas sueltas']]};
 M['2026-11-26']={t:'hx',label:'DIF Power Play (moderado)',km:0,w:1,st:[['Clase DIF','Power Play al 70 %'],['Intensidad','Ayer hiciste el 5x1000: no vayas a tope en los intervalos'],['Ojo','Si las piernas están pesadas, haz los bloques de pierna sin impacto']]};
 M['2026-11-27']={t:'px',label:'Pilates',km:0,w:1,st:[['Plan','Pilates (o Yoga) en lugar de DIF Endurance'],['Por qué','Sería la 5.ª sesión exigente seguida en la semana de recuperación tras Zara. Pilates suelta y mañana hay rodaje'],['Si te ves muy fresco','DIF Endurance suave, nunca a tope']]};
 M['2026-11-28']={t:'e',label:'Rodaje 10 km fácil (si llueve: spinning)',km:10,w:1,st:[['Rodaje','10 km a ritmo fácil, 6:45–7:15 /km, FC en Z2 (por debajo de ~150)'],['Si llueve','Spinning de 45–60 min suave'],['Ojo','Semana de recuperación tras Zara: nada de apretar ni final rápido. Si las piernas van bien en el km 8, puedes acabar en 12 km, pero siempre suave']]};
 M['2026-11-29']={t:'x',label:'Libre: caminata o descanso',km:0,w:1,st:[['Plan','Caminata o senderismo suave, o descanso total'],['Por qué','La semana que viene sube el volumen (30 km y tirada larga de 12 km)']]};
 return M}
function renderCal(){
 const M=dayPlan(),el=$('#cal'),[Y,Mo]=st.pm.split('-').map(Number),first=new Date(Y,Mo-1,1),last=new Date(Y,Mo,0),today=iso(new Date());
 const start=new Date(first);start.setDate(1-((first.getDay()+6)%7));
 const act={};D.filter(r=>RUN(r.type)).forEach(r=>{const k=dayKey(r.startTimeLocal);(act[k]=act[k]||[]).push(r)});
 const I=ICO,C=COL;
 let h=`<h2><span>Calendario · ${first.toLocaleDateString('es',{month:'long',year:'numeric'})}</span><span><button class="back" id="pm0">←</button> <button class="back" id="pm1">→</button></span></h2><div class="cg">`+['Lun','Mar','Mié','Jue','Vie','Sáb','Dom','Semana'].map(x=>`<div class="ch">${x}</div>`).join('');
 for(let w=0;;w++){const ws=new Date(start);ws.setDate(ws.getDate()+7*w);if(ws>last)break;let pk=0,ak=0;
  for(let i=0;i<7;i++){const d=new Date(ws);d.setDate(d.getDate()+i);const k=iso(d),p=M[k],a=act[k],inM=d.getMonth()===Mo-1;
   if(p)pk+=p.km||0;if(a)ak+=a.reduce((x,r)=>x+r.distance/1000,0);
   h+=`<div class="cc${inM?'':' out'}${k===today?' td':''}${k===st.pd?' sel':''}${p&&p.t==='r'?' rc':''}" data-k="${k}"><div class="dn">${d.getDate()}</div>`+
    (p&&p.t!=='rest'?`<div class="chip2" style="border-left:3px solid ${C[p.t]};background:${C[p.t]}1f"><span class="lb">${p.label}</span><b>${I[p.t]} ${p.km?p.km+' km':''}</b></div>`:'')+
    (a?`<div class="done">✓ ${a.reduce((x,r)=>x+r.distance/1000,0).toFixed(1)} km</div>`:'')+`</div>`}
  h+=pk?`<div class="cc sm2"><b>${Math.round(pk)} km</b><span>${ak?ak.toFixed(1)+' hechos':'plan'}</span></div>`:`<div class="cc sm2"><b>${ak?ak.toFixed(1):'–'}</b><span>${ak?'km hechos':''}</span></div>`}
 h+='</div>';const p=M[st.pd];
 h+=`<div class="sm" style="margin-top:8px">Pulsa un día para ver qué hacer · ⚡ calidad · 🏃 rodaje · 🛣️ larga · 🔥 funcional · 💪 funcional fuerza · 🧘 Pilates · 🚴 cycling · 🥾 libre · 🏋️ fuerza · 🏁 carrera · ✓ hecho</div>`;
 el.innerHTML=h;
 const go=n=>{const x=new Date(Y,Mo-1+n,1),k=x.getFullYear()+'-'+pad(x.getMonth()+1);if(k>='2026-11'&&k<='2027-04'){st.pm=k;renderCal()}};
 $('#pm0').onclick=()=>go(-1);$('#pm1').onclick=()=>go(1);
 el.querySelectorAll('.cc[data-k]').forEach(c=>c.onclick=()=>{const k=c.dataset.k;if(M[k])openSession(k);else{const a=D.find(r=>dayKey(r.startTimeLocal)===k);a&&openAct(a.activityId)}})}

/* ---------- AGENDA: resumen de cada día (plan, lo hecho, recuperación y valoración) ---------- */
const lc=s=>/^[A-ZÁÉÍÓÚ][a-záéíóúñ]/.test(s)?s[0].toLowerCase()+s.slice(1):s;
const HRVS={BALANCED:'equilibrada',UNBALANCED:'desequilibrada',LOW:'baja',POOR:'muy baja'};
function agVerdict(k,p,a,h,today,M){
 const runs=a.filter(r=>RUN(r.type)),other=a.filter(r=>!RUN(r.type)),km=runs.reduce((x,r)=>x+r.distance/1000,0);
 const runPlan=p&&['q','e','l','r'].includes(p.t),restPlan=!p||['rest','x'].includes(p.t);
 let v,c;
 if(k>today){v='Próximo';c='#94a3b8'}
 else if(k===today&&!a.length){v='Pendiente';c='#94a3b8'}
 else if(runPlan){
  if(runs.length){const q=p.km?km/p.km:1;
   [v,c]=!p.km||(q>=.85&&q<=1.2)?['Cumplido','#22c55e']:q<.85?[`Más corto (${km.toFixed(1)} de ${p.km} km)`,'#eab308']:[`Más largo (${km.toFixed(1)} de ${p.km} km)`,'#eab308']}
  else if(a.length){v='Cambiado por '+ti(other[0].type)[0].toLowerCase();c='#eab308'}
  else{v='No hecho';c='#ef4444'}}
 else if(!p){v=a.length?'Hecho':'Sin plan';c=a.length?'#22c55e':'#94a3b8'}
 else if(restPlan){
  if(a.length){v=p.t==='x'?'Actividad libre hecha':'Extra en día de descanso';c=p.t==='x'?'#22c55e':'#eab308'}
  else{v='Descanso';c='#94a3b8'}}
 else{if(other.length){v='Cumplido';c='#22c55e'}else if(runs.length){v='Cambiado por carrera';c='#eab308'}else{v='No hecho';c='#ef4444'}}
 if(k>today)return {v,c,txt:''};
 // Intensidad frente a lo que pide la sesión: límites de FC escritos en el plan («< 130», «por debajo de ~150»)
 const lim=[];
 (p?[[p.label,''],...(p.st||[])]:[]).forEach(s=>{const t=s[0]+' '+s[1],m=t.match(/(?:<|por debajo de ~?)\s*(\d{3})/);
  if(m)lim.push([+m[1],/spinning|cycling|bici/i.test(t)?'bike':/rodaje|carrera|\bkm\b/i.test(t)?'run':''])});
 if(p&&['e','l'].includes(p.t)&&!lim.length)lim.push([150,'run']);
 const bike=r=>/cycling|spinning/.test(r.type);
 const soft=p&&(['e','l','px','x','rest','bk'].includes(p.t)||/suave|regenerativ|recuperaci/i.test(p.label));
 const hard=[];
 a.forEach(r=>{const nm=ti(r.type)[0].toLowerCase(),L=lim.find(l=>!l[1]||(l[1]==='bike'?bike(r):RUN(r.type)));
  if(L&&r.averageHR>L[0]+3)hard.push(`${nm} con FC media ${Math.round(r.averageHR)}, por encima del límite de ${L[0]} que pedía el plan`);
  else if(soft&&r.aerobicTrainingEffect>=3.5)hard.push(`${nm} con TE ${r.aerobicTrainingEffect.toFixed(1)}, más de lo que pedía un día suave`)});
 if(hard.length&&c==='#22c55e'){v='Hecho, más intenso';c='#eab308'}
 const T=[],maxTE=Math.max(0,...a.map(r=>r.aerobicTrainingEffect||0));
 // Qué hiciste y si encaja con el plan
 if(a.length){
  T.push('Hiciste '+a.map(r=>`${ti(r.type)[0].toLowerCase()} (${r.distance>500?(r.distance/1000).toFixed(1)+' km, ':''}${fT(r.duration)}${r.averageHR?', FC '+Math.round(r.averageHR):''})`).join(' y ')+'.');
  if(hard.length)T.push('Ojo: '+hard.join('; ')+'.');
  else if(p&&p.t==='r'&&runs.length)T.push('Carrera completada.');
  else if(p&&p.t==='q'&&runs.length)T.push(maxTE>=3?'Buena sesión de calidad: le diste el estímulo que buscaba.':'Sesión de calidad algo floja de estímulo (TE por debajo de 3).');
  else if(c==='#22c55e'&&p)T.push('La intensidad encaja con lo que pedía el plan.');
  else if(c==='#eab308'&&p&&!restPlan&&v!=='Cumplido')T.push(`El plan era «${p.label}».`);
 }else if(k===today)T.push(p?`Hoy toca ${lc(p.label)}${p.km?' ('+p.km+' km)':''}.`:'Hoy no hay nada planificado.');
 else if(p&&!restPlan)T.push(`No registraste la sesión prevista («${p.label}»). No hace falta recuperarla: sigue el plan.`);
 // Cómo llegaste de recuperación
 const bad=h&&((h[2]!=null&&h[2]<60)||(h[11]!=null&&h[11]<35)||h[7]==='LOW'||h[7]==='POOR');
 if(h&&(h[1]!=null||h[11]!=null)){
  const parts=[h[1]!=null?`dormiste ${fH(h[1])}${h[2]!=null?' ('+h[2]+' pts)':''}`:'',h[7]?'VFC '+(HRVS[h[7]]||h[7].toLowerCase()):'',h[11]!=null?`Body Battery ${h[11]} al despertar`:''].filter(Boolean).join(', ');
  const good=h[2]>=75&&h[11]>=70&&!bad;
  T.push(parts.charAt(0).toUpperCase()+parts.slice(1)+(bad?': recuperación justa'+(k===today?', baja un punto la intensidad hoy.':'.'):good?': llegaste bien recuperado.':'.'))}
 // Consejo para el día siguiente (solo ayer y hoy)
 const nd=new Date(k+'T00:00');nd.setDate(nd.getDate()+1);const nk=iso(nd),N=M[nk];
 const yd=new Date(today+'T00:00');yd.setDate(yd.getDate()-1);
 if(N&&k>=iso(yd)){
  const lb=lc(N.label),pre=nk===today?'Hoy toca':'Mañana toca',loaded=hard.length||maxTE>=3.5||bad;
  T.push(`${pre} ${lb}${N.km?' ('+N.km+' km)':''}`+(loaded?(['q','l','r'].includes(N.t)?': llega con las piernas frescas, el resto del día suave y prioriza dormir.':['hx','gym','end','str'].includes(N.t)?': mantén la clase moderada y sin cargar piernas.':': buen día para recuperar.'):N.t==='rest'?': aprovecha para descansar.':'.'))}
 return {v,c,txt:T.join(' ')}}
function renderAg(){
 const M=dayPlan(),today=iso(new Date()),H={},S={},A={};
 (PL.health||[]).forEach(r=>H[r[0]]=r);(PL.stats||[]).forEach(r=>S[r[0]]=r);
 D.forEach(r=>{const k=dayKey(r.startTimeLocal);(A[k]=A[k]||[]).push(r)});
 Object.values(A).forEach(a=>a.sort((x,y)=>x.startTimeLocal<y.startTimeLocal?-1:1));
 const first=[...Object.keys(H),...Object.keys(A)].sort()[0]||today,n=st.agn||30,ks=[];
 for(let i=-2;i<n;i++){const d=new Date(today+'T00:00');d.setDate(d.getDate()-i);const k=iso(d);if(k<first)break;ks.push(k)}
 const wkKm=w=>{let pk=0,ak=0;for(let i=0;i<7;i++){const d=new Date(w+'T00:00');d.setDate(d.getDate()+i);const k=iso(d);pk+=(M[k]&&M[k].km)||0;
  (A[k]||[]).forEach(r=>{if(RUN(r.type))ak+=r.distance/1000})}return [ak,pk]};
 let h='',cw='';
 ks.forEach(k=>{
  const w=wkOf(k);if(w!==cw){cw=w;const [ak,pk]=wkKm(w),e=new Date(w+'T00:00');e.setDate(e.getDate()+6);
   h+=`<div class="agw"><span>Semana del ${fD(w+' 00:00')} al ${fD(iso(e)+' 00:00')}</span><span>🏃 ${ak.toFixed(1)}${pk?' de '+Math.round(pk):''} km</span></div>`}
  const p=M[k],a=A[k]||[],hh=H[k],s=S[k],R=agVerdict(k,p,a,hh,today,M);
  let dl=new Date(k+'T00:00').toLocaleDateString('es',{weekday:'long',day:'numeric',month:'long'});dl=dl[0].toUpperCase()+dl.slice(1);
  h+=`<div class="card ag" style="border-left:4px solid ${R.c}${k>today?';opacity:.75':''}"><div class="agh"><div>`+
   `<b>${dl}</b>${k===today?' <span class="agv" style="background:var(--ac);color:#fff;padding:1px 8px">Hoy</span>':''}`+
   `<div class="sm${p?' pl':''}"${p?` onclick="openSession('${k}')"`:''}>${p?`${ICO[p.t]||'😴'} Plan: ${p.label}${p.km?' · '+p.km+' km':''}`:'Fuera del plan'}</div></div>`+
   `<span class="agv" style="color:${R.c};background:${R.c}1f">${R.v}</span></div>`+
   a.map(r=>`<div class="aga" onclick="openAct(${r.activityId})">${ti(r.type)[1]} ${r.activityName||ti(r.type)[0]} · ${r.distance>0?(r.distance/1000).toFixed(2)+' km · ':''}${fT(r.duration)}${RUN(r.type)?' · '+fP(r.averageSpeed)+' /km':''}${r.averageHR?' · FC '+Math.round(r.averageHR):''}${r.aerobicTrainingEffect?' · TE '+r.aerobicTrainingEffect.toFixed(1):''} →</div>`).join('')+
   ((hh||s)&&k<=today?`<div class="agr">`+[
    hh&&hh[1]!=null?`<span>Sueño <b>${fH(hh[1])}</b>${hh[2]!=null?' · '+hh[2]+' pts':''}</span>`:'',
    hh&&hh[5]!=null?`<span>VFC <b>${hh[5]} ms</b>${hh[7]?' · '+(HRVS[hh[7]]||hh[7].toLowerCase()):''}</span>`:'',
    hh&&hh[10]!=null?`<span>FC reposo <b>${hh[10]}</b></span>`:'',
    hh&&hh[11]!=null?`<span>Body Battery <b>${hh[11]}</b> al despertar</span>`:'',
    hh&&hh[14]!=null?`<span>Estrés <b>${hh[14]}</b></span>`:'',
    s?`<span>Pasos <b>${s[1].toLocaleString('es-ES')}</b></span>`:''].join('')+`</div>`:'')+
   (R.txt?`<p class="agn">${R.txt}</p>`:'')+`</div>`});
 h+=ks.at(-1)>first?`<div style="text-align:center;margin:16px 0"><button class="btn" id="agm">Ver 30 días más</button></div>`:'';
 $('#ag').innerHTML=h;const b=$('#agm');if(b)b.onclick=()=>{st.agn=n+30;renderAg()}}

/* ---------- NUTRICIÓN ---------- */
const NUT={hard:['Duro','#f97316',[2400,2500],[300,330]],mid:['Medio','#eab308',[2100,2100],[240,240]],easy:['Suave','#14b8a6',[1800,1900],[180,180]]};
const RACEWK=[0,3,12,15,19,21];
function nutDay(k,p){if(!p)return null;const type=['q','l','r'].includes(p.t)?'hard':['hx','e','str','bk','gym','end'].includes(p.t)?'mid':'easy';
 const why=k<'2026-11-23'?'empiezas el 23/11':RACEWK.includes(p.w)?'semana de carrera':(k>='2026-12-24'&&k<='2027-01-01')?'Navidad: mantener':'';
 const n=NUT[type],add=why?300:0,r=a=>a[0]===a[1]?'~'+a[0]:a[0]+'–'+a[1];
 return {type,name:n[0],col:n[1],kcalN:(n[2][0]+n[2][1])/2+add,kcal:r(n[2].map(x=>x+add)),hc:r(n[3].map(x=>x+(add?75:0)))+' g',why}}
function renderNu(){
 const W=PL.weight,s=W.series,today=iso(new Date()),M=dayPlan();
 const cur=s.length?s.at(-1)[1]:W.profile,src=s.length?'último pesaje · '+fD(s.at(-1)[0]+' 00:00'):'peso del perfil de Garmin';
 const nd=nutDay(today,M[today]);
 // gasto medio (Garmin) y proyección de pérdida de peso
 const SS=(PL.stats||[]).filter(r=>r[0]<today&&r[3]>0),av=a=>a.length?Math.round(a.reduce((x,r)=>x+r[3],0)/a.length):0;
 const gAll=av(SS),g30=av(SS.slice(-30)),meta=69.5;
 const proj=(gasto)=>{let kg=0,hit=null,eneKg=null,days=0,sumIn=0;const d=new Date('2026-11-23T00:00'),end=new Date('2027-04-04T00:00');
  while(d<=end){const k=iso(d),n=nutDay(k,M[k]);if(n){if(!n.why){sumIn+=n.kcalN;days++}
   if(cur&&!hit){kg+=(gasto-n.kcalN)/7700;if(cur-kg<=meta)hit=k}}
   if(k==='2027-01-31')eneKg=kg;d.setDate(d.getDate()+1)}
  return {hit,eneKg,inAvg:days?Math.round(sumIn/days):0}};
 const PG=proj(gAll),PP=proj(2400);
 const fx=v=>v.toLocaleString('es-ES',{minimumFractionDigits:1,maximumFractionDigits:1});
 let h=`<div class="grid">`+
  `<div class="card c12" style="border-left:4px solid #22c55e"><h2>Gasto y pérdida prevista</h2><div class="kp" style="margin-top:0">`+
   `<div><b>${gAll.toLocaleString('es-ES')} kcal</b><span>Gasto medio diario según Garmin (${SS.length} días)</span></div>`+
   `<div><b>${g30.toLocaleString('es-ES')} kcal</b><span>Gasto medio, últimos 30 días</span></div>`+
   `<div><b>${PG.inAvg.toLocaleString('es-ES')} kcal</b><span>Lo que comerás de media en días con déficit</span></div>`+
   `<div><b>${(gAll-PG.inAvg).toLocaleString('es-ES')} kcal</b><span>Déficit medio diario (gasto Garmin)</span></div>`+
   `<div><b>${fx((gAll-PG.inAvg)*7/7700)} kg</b><span>Pérdida por semana (gasto Garmin)</span></div></div>`+
   `<table style="margin-top:6px"><thead><tr><th>Escenario</th><th>Gasto diario</th><th>Perdido a 31/01</th><th>Peso a 31/01</th><th>Llegas a 69,5 kg</th></tr></thead><tbody>`+
   [['Según Garmin',gAll,PG],['Prudente (Garmin suele sobrestimar)',2400,PP]].map(([n,g,P])=>`<tr><td>${n}</td><td>${g.toLocaleString('es-ES')} kcal</td><td>${fx(Math.min(P.eneKg||0,(cur||0)-meta))} kg</td><td>${cur?fx(Math.max(meta,cur-(P.eneKg||0))):'–'} kg</td><td>${P.hit?fD(P.hit+' 00:00'):'después del 4/04'}</td></tr>`).join('')+
   `</tbody></table><div class="sm" style="margin-top:8px">Cálculo: (gasto − lo que comes) ÷ 7700 kcal por kg, desde el 23/11. Sin déficit en semanas de carrera ni en Navidad. Al llegar a 69,5 kg pasas a comer para mantener. Es una estimación: el peso real dirá si hay que ajustar.</div></div>`+
  `<div class="card kpi c3"><b>${cur??'–'} kg</b><span>Peso actual</span><br><small>${src}</small></div>`+
  `<div class="card kpi c3"><b>&lt; 70 kg</b><span>Objetivo</span><br><small>hacia finales de enero</small></div>`+
  `<div class="card kpi c3"><b>${cur?Math.max(0,cur-69.5).toFixed(1):'–'} kg</b><span>Faltan (hasta 69,5)</span><br><small>a ~0,3 kg por semana</small></div>`+
  `<div class="card kpi c3"><b>~140 g</b><span>Proteína diaria</span><br><small>y ~65 g de grasa, todos los días</small></div>`;
 if(nd){const p=M[today];h+=`<div class="card c12" style="border-left:4px solid ${nd.col}"><h2>Hoy · ${fD(today+' 00:00')}</h2><div class="kp"><div><b>${nd.name}</b><span>Tipo de día (${p.label})</span></div><div><b>${nd.kcal} kcal</b><span>Calorías</span></div><div><b>${nd.hc}</b><span>Carbohidratos</span></div>${nd.why?`<div><b>Sin déficit</b><span>${nd.why}</span></div>`:''}</div></div>`}
 // semana
 const d0=new Date(today+'T00:00');d0.setDate(d0.getDate()-((d0.getDay()+6)%7));
 h+=`<div class="card c12"><h2>Esta semana</h2><div style="display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px">`;
 for(let i=0;i<7;i++){const x=new Date(d0);x.setDate(x.getDate()+i);const k=iso(x),p=M[k],n=nutDay(k,p);
  h+=`<div style="border:1px solid var(--bd);border-top:4px solid ${n?n.col:'var(--bd)'};border-radius:8px;padding:6px;min-width:0;${k===today?'box-shadow:0 0 0 1px var(--ac)':''}"><div class="sm">${['Lun','Mar','Mié','Jue','Vie','Sáb','Dom'][i]} ${x.getDate()}</div>${n?`<b style="font-size:13px">${n.name}</b><div class="sm">${n.kcal} kcal</div><div class="sm">HC ${n.hc}</div>`:'<div class="sm">–</div>'}</div>`}
 h+=`</div></div>`;
 // tabla
 h+=`<div class="card c6"><h2>Calorías por tipo de día</h2><div class="tw" style="max-height:none"><table><thead><tr><th>Tipo</th><th>Cuándo</th><th>Con déficit</th><th>Sin déficit</th><th>Carbohidratos</th></tr></thead><tbody>${[['hard','Mié series · Sáb larga · carrera'],['mid','Lun funcional · Mar rodaje · Jue funcional fuerza · cycling'],['easy','Vie Pilates · Dom libre']].map(([t,w])=>{const n=NUT[t];return `<tr><td><span style="color:${n[1]}">●</span> ${n[0]}</td><td style="text-align:left;white-space:normal">${w}</td><td>${n[2][0]===n[2][1]?'~'+n[2][0]:n[2].join('–')}</td><td>${n[2][0]===n[2][1]?'~'+(n[2][0]+300):n[2].map(x=>x+300).join('–')}</td><td>${n[3][0]===n[3][1]?'~'+n[3][0]:n[3].join('–')} g</td></tr>`}).join('')}</tbody></table></div><div class="sm" style="margin-top:8px">Sin déficit: hasta el 22/11, semanas de carrera y Navidad (24/12–1/01). Media semanal con déficit: ~2100 kcal frente a un gasto estimado de ~2400.</div></div>`;
 h+=`<div class="card c6"><h2>Peso</h2><div id="wg"></div></div>`;
 // menús
 const menu=(t,items)=>`<div class="card c6"><h2>${t}</h2>${items.map((x,i)=>`<div style="display:flex;gap:12px;padding:7px 0;${i?'border-top:1px solid var(--bd)':''}"><b style="min-width:110px">${x[0]}</b><span>${x[1]}</span></div>`).join('')}</div>`;
 h+=menu('Ejemplo · día duro (miércoles de series)',[['Desayuno','80 g de avena con leche, un plátano y 2 huevos revueltos'],['Comida','120 g de arroz (en crudo), 180 g de pollo o pescado, ensalada con 1 cucharada de aceite'],['Antes','1–2 h antes de las series: una tostada con miel o una fruta'],['Después','Yogur griego o skyr con fruta y un puñado de cereales'],['Cena','250 g de patata o boniato, 150 g de salmón o ternera magra, verduras']]);
 h+=menu('Ejemplo · día suave (jueves)',[['Desayuno','2 tostadas integrales con tomate, aceite y jamón, café con leche'],['Comida','Legumbres con verduras y 150 g de pollo o atún'],['Merienda','Skyr o queso fresco batido con frutos rojos'],['Cena','Tortilla de 2–3 huevos o pescado blanco, mucha verdura y un pan pequeño']]);
 h+=`<div class="card c12"><h2>Reglas</h2>${[['🏁 Carreras','Semana de carrera sin déficit, y 2 días antes de cada carrera, más carbohidratos'],['🛣️ Tiradas largas','Si pasan de 75 min, gel o bebida con carbohidratos durante la carrera. No cuenta para el déficit'],['🎄 Navidad','Del 24/12 al 1/01, mantener peso, no intentar bajar'],['🎯 Al llegar a menos de 70 kg','Sube a ~2400 kcal para mantener durante la preparación de la media'],['⚠️ Señales de alarma','Si duermes peor, notas las series pesadas o estás muy cansado varios días, sube ~200 kcal'],['⚖️ Pesarse','2–3 veces por semana, en ayunas. Fíjate en la media semanal. Regístralo en Garmin Connect y aparecerá aquí'],['🩺 Aviso','Orientación general, no consejo médico. Si tienes alguna condición de salud, consulta a un profesional']].map((x,i)=>`<div style="display:flex;gap:12px;padding:7px 0;${i?'border-top:1px solid var(--bd)':''}"><b style="min-width:190px">${x[0]}</b><span>${x[1]}</span></div>`).join('')}</div></div>`;
 $('#nu').innerHTML=h;
 if(s.length>=2)line($('#wg'),s.map(x=>+new Date(x[0]+'T00:00')),[{y:s.map(x=>x[1]),color:'#0ea5e9',fmt:v=>v.toFixed(1)+' kg',label:'Peso'},{y:s.map(()=>70),color:'#22c55e',fmt:v=>v.toFixed(1)+' kg',label:'Objetivo'}],{xfmt:v=>new Date(v).toLocaleDateString('es',{day:'numeric',month:'short'})});
 else $('#wg').innerHTML=`<div class="empty">Aún no hay pesajes en Garmin.<br>Regístralos en Garmin Connect (o con una báscula conectada) y la gráfica aparecerá tras la sincronización diaria.</div>`}

// Los filtros de periodo y tipo solo afectan a Entrenamientos
function setTab(){document.querySelectorAll('#tabs button').forEach(b=>b.classList.toggle('on',b.dataset.t===st.tab));['hoy','rs','ag','rd','ls','pl','nu'].forEach(t=>$('#'+t).hidden=st.tab!==t);$('#chips').hidden=$('#rng').hidden=st.tab!=='ls';({hoy:renderHoy,rs:renderRs,ag:renderAg,rd:renderRd,ls:renderLs,pl:renderPl,nu:renderNu})[st.tab]()}
function renderChips(){const base=D.filter(r=>r.startTimeLocal.slice(0,10)>=cutoff()),c={};base.forEach(r=>c[r.type]=(c[r.type]||0)+1);
 $('#chips').innerHTML=`<button class="chip ${st.type==='all'?'on':''}" data-t="all">Todos <em>${base.length}</em></button>`+Object.entries(c).sort((a,b)=>b[1]-a[1]).map(([t,n])=>`<button class="chip ${st.type===t?'on':''}" data-t="${t}"><i style="background:${ti(t)[2]}"></i>${ti(t)[0]} <em>${n}</em></button>`).join('');
 document.querySelectorAll('.chip').forEach(b=>b.onclick=()=>{st.type=b.dataset.t;renderChips();setTab()})}
document.querySelectorAll('#tabs button').forEach(b=>b.onclick=()=>{st.tab=b.dataset.t;setTab()});
document.querySelectorAll('#rng button').forEach(b=>b.onclick=()=>{st.range=+b.dataset.r;document.querySelectorAll('#rng button').forEach(x=>x.classList.toggle('on',x===b));st.type='all';renderChips();setTab()});
/* tema claro / oscuro / automático (preferencia local del navegador) */
(()=>{const r=document.documentElement,b=$('#theme'),seq=['','light','dark'],lab={'':'◐','light':'☀','dark':'☾'};
 let t='';try{t=localStorage.getItem('theme')||''}catch(e){}
 const ap=()=>{if(t)r.dataset.theme=t;else delete r.dataset.theme;b.textContent=lab[t];b.title='Tema: '+(t||'automático')};ap();
 b.onclick=()=>{t=seq[(seq.indexOf(t)+1)%3];try{localStorage.setItem('theme',t)}catch(e){}ap();setTab()}})();
renderChips();setTab();
</script></body></html>"""

def js(o, **kw):
    return json.dumps(o, separators=(",", ":"), **kw).replace("</", "<\\/")


from datetime import datetime
html = TEMPLATE.replace("__BUILT__", datetime.now().strftime("%d/%m/%Y %H:%M")).replace("__NACT__", str(len(rows))) \
    .replace("__DATA__", js(rows, ensure_ascii=False)).replace("__DET__", js(DET)).replace("__PLAN__", js(PLAN, ensure_ascii=False))
# Diseño móvil (el mismo en la web y en la APK): ui/mobile.css y ui/mobile.js se incrustan en el HTML
UI = ROOT / "ui"
_css = (UI / "mobile.css").read_text(encoding="utf-8")
_js = (UI / "mobile.js").read_text(encoding="utf-8")
assert html.count("</style></head>") == 1 and html.endswith("</script></body></html>")
html = html.replace("</style></head>", _css + "</style></head>", 1)
html = html[: -len("</body></html>")] + "<script>" + _js + "</script></body></html>"
(ROOT / "dashboard.html").write_text(html, encoding="utf-8")
print("dashboard.html generado:", len(rows), "actividades,", round(len(html) / 1024), "KB")

# Comprobación automática del HTML generado (spec 0005): si falla, sale con error para que
# «Actualizar dashboard.bat» se pare y lo enseñe.
import sys
from comprobar import dashboard as _comprobar
sys.exit(_comprobar(ROOT / "dashboard.html"))
