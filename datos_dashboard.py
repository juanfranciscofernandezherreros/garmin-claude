"""Los datos del dashboard, calculados desde Supabase (spec 0049).

construir() devuelve lo que la página necesita: D (actividades), X (detalle), PL (plan, salud, forma y Resumen)
y la hora de la lectura. La usan build_dashboard.py, para generar el HTML y las apps, y notas_local.py, para
servir el dashboard al día. Si algo falla, lanza ErrorDatos con un mensaje que se puede enseñar.
"""
import json
from datetime import datetime

import datos_bd
import plan_bd


class ErrorDatos(Exception):
    """Fallo que impide construir los datos. El mensaje no lleva la cadena de conexión."""


def construir():
    # Todo sale de Supabase (spec 0041). Si no se puede leer, se para aquí y el dashboard anterior no se toca.
    try:
        BD = datos_bd.leer_todo()
    except plan_bd.PlanError as e:
        raise ErrorDatos(f"No se puede generar el dashboard: {e}.")
    if not BD["actividades"]:
        raise ErrorDatos("No hay actividades en Supabase: ejecuta antes garmin_sync.py.")
    acts = BD["actividades"]
    METRICAS = BD["metricas"]


    def rnd(v, n=1):
        return None if v is None else round(v, n)


    KEYS = ["activityId", "activityName", "startTimeLocal", "distance", "duration", "calories", "averageHR",
            "maxHR", "elevationGain", "averageSpeed", "aerobicTrainingEffect", "vO2MaxValue",
            "activityTrainingLoad", "locationName",
            # técnica de carrera (spec 0055): cm, ms, cm y %
            "avgStrideLength", "avgGroundContactTime", "avgVerticalOscillation", "avgVerticalRatio"]
    rows = []
    for a in acts:
        r = {k: a.get(k) for k in KEYS}
        r["type"] = a["activityType"]["typeKey"]
        r["fs"] = [rnd(a.get("fastestSplit_1000"), 0), rnd(a.get("fastestSplit_1609"), 0), rnd(a.get("fastestSplit_5000"), 0)]
        for k in ("distance", "duration", "averageSpeed", "avgStrideLength", "avgGroundContactTime",
                  "avgVerticalOscillation", "avgVerticalRatio"):
            r[k] = rnd(r[k], 2)
        rows.append(r)
    rows.sort(key=lambda r: r["startTimeLocal"], reverse=True)

    MAXPTS = 160


    def down(v, step):
        return None if v is None else v[::step]


    DET = {}
    for r in rows:
        d = BD["detalles"].get(r["activityId"])
        if d is None:
            continue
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

    # Plan de entrenamiento: vive en Supabase (spec 0040); se cambia con plan_bd.py, sin tocar código.
    # Por dentro se mantienen los nombres de siempre (races, weeks, detail) para no cambiar el resto del programa.
    def cargar_plan(p):
        falta = [k for k in ("objetivo", "bloques", "semana_tipo", "sin_deficit") if k not in p["textos"]]
        if falta:
            raise ErrorDatos(f"Plan: faltan los textos {', '.join(falta)} (spec 0063).")
        p = plan_bd.resolver(p)
        try:
            detalle = {int(k): v for k, v in p["detalle"].items()}  # coach.py busca la semana por número
        except ValueError:
            raise ErrorDatos("Plan: las claves de «detalle» deben ser números de semana.")
        return {"races": p["carreras"], "weeks": p["semanas"], "detail": detalle, "dias": p["dias"], "textos": p["textos"]}


    try:
        _plan = plan_bd.leer()
    except plan_bd.PlanError as e:
        raise ErrorDatos(f"No se puede leer el plan: {e}.")
    # Formato del plan (spec 0010): con errores se para antes de generar nada
    from comprobar import plan as _validar_plan
    if _validar_plan(datos=_plan):
        raise ErrorDatos("El plan tiene errores de formato (detalle arriba). Corrígelos con plan_bd.py y vuelve a generar.")
    PLAN = cargar_plan(_plan)

    # Peso: pesajes de Garmin (si los hay) y peso del perfil como respaldo
    WEIGHT = {"profile": None, "series": []}
    try:
        prof = METRICAS["perfil"]
        WEIGHT["profile"] = round(prof["userData"]["weight"] / 1000, 1)
    except Exception:
        pass
    # Pesajes de Garmin y apuntados a mano: los de mano mandan sobre los de Garmin del mismo día
    WEIGHT["series"] = sorted([d, w] for d, w in {**BD["pesos"]["garmin"], **BD["pesos"]["manual"]}.items())
    # Al dashboard llegan como objetos {fecha, kg} (spec 0015); arriba se ordenan como pares
    WEIGHT["series"] = [{"fecha": d, "kg": w} for d, w in WEIGHT["series"]]
    PLAN["weight"] = WEIGHT
    # Báscula (spec 0060): composición corporal, de la medición más antigua a la más nueva
    PLAN["bascula"] = BD.get("bascula") or []

    # Umbral de lactato: {fecha, velocidad (m/s), fc, potencia (W)} (spec 0015). Garmin guarda la velocidad en décimas de m/s
    LT = {}
    if METRICAS.get("lactato"):
        lt = METRICAS["lactato"]
        for key, campo, f in (("speed", "velocidad", lambda v: round(v * 10, 3)), ("heart_rate", "fc", round), ("power", "potencia", round)):
            for x in lt.get(key) or []:
                if x.get("value") is not None:
                    LT.setdefault(x["from"], {"fecha": x["from"], "velocidad": None, "fc": None, "potencia": None})[campo] = f(x["value"])
    PLAN["lt"] = sorted(LT.values(), key=lambda r: r["fecha"])

    # Pasos y calorías diarias (spec 0007): objetos {fecha, pasos, objetivo, kcal, kcal_activas}
    STATS = []
    for fecha, s in sorted(BD["diario"]["stats"].items()):
        s = s or {}
        if s.get("totalSteps") is not None or s.get("totalKilocalories"):
            STATS.append({"fecha": fecha, "pasos": s.get("totalSteps") or 0, "objetivo": s.get("dailyStepGoal") or 10000,
                          "kcal": round(s.get("totalKilocalories") or 0), "kcal_activas": round(s.get("activeKilocalories") or 0)})
    PLAN["stats"] = STATS
    # Última sincronización con Garmin (spec 0052), en la hora del ordenador: «AAAA-MM-DDTHH:MM» o None
    PLAN["sync"] = BD["sync"].astimezone().strftime("%Y-%m-%dT%H:%M") if BD.get("sync") else None


    def hrs(s):
        return None if not s else round(s / 3600, 2)


    # Recuperación diaria (spec 0007): objetos {fecha, sueno_h, sueno_pts, profundo_h, rem_h, vfc, vfc_7d, vfc_estado,
    #  vfc_baja, vfc_alta, fc_reposo, bb_despertar, bb_max, bb_min, estres}
    HEALTH = []
    for fecha, s in sorted(BD["diario"]["stats"].items()):
        s = s or {}
        sl = (BD["diario"]["sleep"].get(fecha) or {}).get("dailySleepDTO") or {}
        hv = (BD["diario"]["hrv"].get(fecha) or {}).get("hrvSummary") or {}
        bl = hv.get("baseline") or {}
        stress = s.get("averageStressLevel")
        HEALTH.append({"fecha": fecha, "sueno_h": hrs(sl.get("sleepTimeSeconds")),
                       "sueno_pts": ((sl.get("sleepScores") or {}).get("overall") or {}).get("value"),
                       "profundo_h": hrs(sl.get("deepSleepSeconds")), "rem_h": hrs(sl.get("remSleepSeconds")),
                       "vfc": hv.get("lastNightAvg"), "vfc_7d": hv.get("weeklyAvg"), "vfc_estado": hv.get("status"),
                       "vfc_baja": bl.get("balancedLow"), "vfc_alta": bl.get("balancedUpper"),
                       "fc_reposo": s.get("restingHeartRate"), "bb_despertar": s.get("bodyBatteryAtWakeTime"),
                       "bb_max": s.get("bodyBatteryHighestValue"), "bb_min": s.get("bodyBatteryLowestValue"),
                       "estres": stress if stress is not None and stress >= 0 else None})
    PLAN["health"] = HEALTH

    # VO2 max diario {fecha, valor} (spec 0068) y predicciones de carrera {fecha, t5k, t10k, media, maraton} en segundos (spec 0015)
    PLAN["vo2"] = [{"fecha": d, "valor": v} for d, v in sorted(
                       [g["calendarDate"], g.get("vo2MaxPreciseValue") or g.get("vo2MaxValue")]
                       for g in ((x or {}).get("generic") for x in (METRICAS.get("vo2max") or []))
                       if g and g.get("calendarDate") and (g.get("vo2MaxPreciseValue") or g.get("vo2MaxValue")))]
    PLAN["pred"] = [{"fecha": d, "t5k": a, "t10k": b, "media": c, "maraton": m} for d, a, b, c, m in sorted(
                        {x["calendarDate"]: [x["calendarDate"], x.get("time5K"), x.get("time10K"), x.get("timeHalfMarathon"),
                                             x.get("timeMarathon")]
                         for x in (METRICAS.get("predicciones") or []) if x and x.get("calendarDate")}.values())]

    # Zapatillas, estado de entrenamiento y equilibrio de carga (spec 0055); None si aún no se han sincronizado
    PLAN["material"] = METRICAS.get("material")
    PLAN["estado"] = METRICAS.get("estado_entrenamiento")
    PLAN["equilibrio"] = METRICAS.get("equilibrio_carga")

    # Resumen del entrenador personal (coach.py): se recalcula en cada generación
    from coach import coach as _coach
    try:
        _lthr = (METRICAS.get("perfil") or {}).get("userData", {}).get("lactateThresholdHeartRate")
        PLAN["coach"] = _coach(rows, DET, PLAN, lthr=_lthr)
    except Exception as e:  # el dashboard se genera aunque falle el análisis
        print("Aviso: no se pudo generar el resumen del entrenador:", e)
        PLAN["coach"] = None

    return {"D": rows, "X": DET, "PL": PLAN, "leido": datetime.now().strftime("%d/%m/%Y %H:%M")}
