"""Transformaciones de lo guardado de Garmin a los datos del dashboard (spec 0089, T015).
Traslado de datos_dashboard.construir(), sin cambios de lógica. Solo stdlib.

Las entradas son lo que devuelven las lecturas (actividades, detalles, diario, métricas y pesos) y el plan ya
resuelto. El resumen del entrenador no se calcula aquí.
"""
MAXPTS = 160
CLAVES = ["activityId", "activityName", "startTimeLocal", "distance", "duration", "calories", "averageHR",
          "maxHR", "elevationGain", "averageSpeed", "aerobicTrainingEffect", "vO2MaxValue",
          "activityTrainingLoad", "locationName",
          # técnica de carrera (spec 0055): cm, ms, cm y %
          "avgStrideLength", "avgGroundContactTime", "avgVerticalOscillation", "avgVerticalRatio"]
CON_DOS_DECIMALES = ("distance", "duration", "averageSpeed", "avgStrideLength", "avgGroundContactTime",
                     "avgVerticalOscillation", "avgVerticalRatio")
TEXTOS_OBLIGATORIOS = ("objetivo", "bloques", "semana_tipo", "sin_deficit")


class PlanInvalido(ValueError):
    """El plan no tiene la forma que necesita el dashboard. El mensaje se puede enseñar."""


def _redondear(v, n=1):
    return None if v is None else round(v, n)


def filas_actividades(actividades):
    """D: una fila por actividad, de la más reciente a la más antigua."""
    filas = []
    for a in actividades:
        r = {k: a.get(k) for k in CLAVES}
        r["type"] = a["activityType"]["typeKey"]
        r["fs"] = [_redondear(a.get(f"fastestSplit_{m}"), 0) for m in (1000, 1609, 5000)]
        for k in CON_DOS_DECIMALES:
            r[k] = _redondear(r[k], 2)
        filas.append(r)
    filas.sort(key=lambda r: r["startTimeLocal"], reverse=True)
    return filas


def _detalle_de(d):
    o = {}
    o["laps"] = [[_redondear(v.get("distance"), 0), _redondear(v.get("duration"), 0), v.get("averageHR"),
                  v.get("maxHR"), _redondear(v.get("averageSpeed"), 3), v.get("elevationGain"),
                  _redondear(v.get("averageRunCadence"), 0), v.get("averagePower")]
                 for v in (d.get("splits") or {}).get("lapDTOs", [])]
    o["zones"] = [[z["zoneNumber"], round(z["secsInZone"]), z["zoneLowBoundary"]] for z in (d.get("hr_zones") or [])]
    w = d.get("weather") or {}
    if w.get("temp") is not None:  # Garmin la da en Fahrenheit
        o["wx"] = [round((w["temp"] - 32) * 5 / 9), w.get("relativeHumidity"), w.get("windSpeed")]
    s = d.get("series") or {}
    indices = {m["key"]: m["metricsIndex"] for m in s.get("metricDescriptors", [])}
    muestras = [m["metrics"] for m in s.get("activityDetailMetrics", [])]
    if muestras:
        muestras = muestras[::max(1, len(muestras) // MAXPTS)]

        def columna(clave, n):
            i = indices.get(clave)
            return None if i is None else [_redondear(m[i], n) for m in muestras]

        series = {"t": columna("sumDuration", 0), "hr": columna("directHeartRate", 0),
                  "sp": columna("directSpeed", 2), "el": columna("directElevation", 0),
                  "cad": columna("directRunCadence", 0), "pw": columna("directPower", 0)}
        o["s"] = {k: v for k, v in series.items() if v and any(x is not None for x in v)}
    ejercicios = []
    for st in (d.get("exercise_sets") or {}).get("exerciseSets", []) or []:
        if st.get("setType") != "ACTIVE":
            continue
        ex = (st.get("exercises") or [{}])[0]
        ejercicios.append([ex.get("name") or ex.get("category"), st.get("repetitionCount"), st.get("weight"),
                           round(st.get("duration") or 0)])
    if ejercicios:
        o["sets"] = ejercicios
    return o


def detalles_actividades(filas, detalles):
    """X: parciales, zonas, tiempo, series reducidas y ejercicios de las actividades que tienen detalle."""
    salida = {}
    for r in filas:
        d = detalles.get(r["activityId"])
        if d is not None:
            salida[r["activityId"]] = _detalle_de(d)
    return salida


def comprobar_textos(plan):
    """Los textos que el dashboard no puede suplir (spec 0063)."""
    falta = [k for k in TEXTOS_OBLIGATORIOS if k not in plan["textos"]]
    if falta:
        raise PlanInvalido(f"Plan: faltan los textos {', '.join(falta)} (spec 0063).")


def plan_interno(resuelto):
    """El plan resuelto con los nombres que usa el programa (races, weeks, detail)."""
    try:
        detalle = {int(k): v for k, v in resuelto["detalle"].items()}  # la semana se busca por número
    except ValueError:
        raise PlanInvalido("Plan: las claves de «detalle» deben ser números de semana.")
    return {"races": resuelto["carreras"], "weeks": resuelto["semanas"], "detail": detalle,
            "dias": resuelto["dias"], "textos": resuelto["textos"]}


def peso(metricas, pesos):
    """Pesajes de Garmin y apuntados a mano (estos mandan el mismo día) y peso del perfil como respaldo."""
    perfil = None
    try:
        perfil = round(metricas["perfil"]["userData"]["weight"] / 1000, 1)
    except Exception:  # sin perfil o sin peso: no hay respaldo
        pass
    serie = sorted({**pesos["garmin"], **pesos["manual"]}.items())
    return {"profile": perfil, "series": [{"fecha": d, "kg": w} for d, w in serie]}


def umbral_lactato(metricas):
    """{fecha, velocidad (m/s), fc, potencia (W)}. Garmin guarda la velocidad en décimas de m/s."""
    por_fecha = {}
    lt = metricas.get("lactato")
    if lt:
        for clave, campo, f in (("speed", "velocidad", lambda v: round(v * 10, 3)),
                                ("heart_rate", "fc", round), ("power", "potencia", round)):
            for x in lt.get(clave) or []:
                if x.get("value") is not None:
                    fila = por_fecha.setdefault(x["from"], {"fecha": x["from"], "velocidad": None, "fc": None,
                                                            "potencia": None})
                    fila[campo] = f(x["value"])
    return sorted(por_fecha.values(), key=lambda r: r["fecha"])


def pasos_diarios(diario):
    """{fecha, pasos, objetivo, kcal, kcal_activas} de los días con pasos o calorías."""
    salida = []
    for fecha, s in sorted(diario["stats"].items()):
        s = s or {}
        if s.get("totalSteps") is not None or s.get("totalKilocalories"):
            salida.append({"fecha": fecha, "pasos": s.get("totalSteps") or 0,
                           "objetivo": s.get("dailyStepGoal") or 10000,
                           "kcal": round(s.get("totalKilocalories") or 0),
                           "kcal_activas": round(s.get("activeKilocalories") or 0)})
    return salida


def _horas(segundos):
    return None if not segundos else round(segundos / 3600, 2)


def recuperacion_diaria(diario):
    """Sueño, VFC, pulso en reposo, Body Battery y estrés de cada día."""
    salida = []
    for fecha, s in sorted(diario["stats"].items()):
        s = s or {}
        sueno = (diario["sleep"].get(fecha) or {}).get("dailySleepDTO") or {}
        vfc = (diario["hrv"].get(fecha) or {}).get("hrvSummary") or {}
        base = vfc.get("baseline") or {}
        estres = s.get("averageStressLevel")
        salida.append({"fecha": fecha, "sueno_h": _horas(sueno.get("sleepTimeSeconds")),
                       "sueno_pts": ((sueno.get("sleepScores") or {}).get("overall") or {}).get("value"),
                       "profundo_h": _horas(sueno.get("deepSleepSeconds")),
                       "rem_h": _horas(sueno.get("remSleepSeconds")),
                       "vfc": vfc.get("lastNightAvg"), "vfc_7d": vfc.get("weeklyAvg"), "vfc_estado": vfc.get("status"),
                       "vfc_baja": base.get("balancedLow"), "vfc_alta": base.get("balancedUpper"),
                       "fc_reposo": s.get("restingHeartRate"), "bb_despertar": s.get("bodyBatteryAtWakeTime"),
                       "bb_max": s.get("bodyBatteryHighestValue"), "bb_min": s.get("bodyBatteryLowestValue"),
                       "estres": estres if estres is not None and estres >= 0 else None})
    return salida


def vo2_diario(metricas):
    """{fecha, valor} del VO2 máx. (spec 0068)."""
    genericos = ((x or {}).get("generic") for x in (metricas.get("vo2max") or []))
    pares = sorted([g["calendarDate"], g.get("vo2MaxPreciseValue") or g.get("vo2MaxValue")] for g in genericos
                   if g and g.get("calendarDate") and (g.get("vo2MaxPreciseValue") or g.get("vo2MaxValue")))
    return [{"fecha": d, "valor": v} for d, v in pares]


def predicciones(metricas):
    """{fecha, t5k, t10k, media, maraton} en segundos; si un día se repite, manda la última."""
    por_fecha = {x["calendarDate"]: [x["calendarDate"], x.get("time5K"), x.get("time10K"),
                                     x.get("timeHalfMarathon"), x.get("timeMarathon")]
                 for x in (metricas.get("predicciones") or []) if x and x.get("calendarDate")}
    return [{"fecha": d, "t5k": a, "t10k": b, "media": c, "maraton": m}
            for d, a, b, c, m in sorted(por_fecha.values())]


def componer(bd, plan):
    """(D, X, PL) a partir de lo leído de la base y del plan interno. PL va sin «coach»."""
    metricas = bd["metricas"]
    filas = filas_actividades(bd["actividades"])
    pl = dict(plan)
    pl["weight"] = peso(metricas, bd["pesos"])
    pl["bascula"] = bd.get("bascula") or []
    pl["lt"] = umbral_lactato(metricas)
    pl["stats"] = pasos_diarios(bd["diario"])
    # Última sincronización, en la hora del ordenador: «AAAA-MM-DDTHH:MM» o None
    pl["sync"] = bd["sync"].astimezone().strftime("%Y-%m-%dT%H:%M") if bd.get("sync") else None
    pl["health"] = recuperacion_diaria(bd["diario"])
    pl["vo2"] = vo2_diario(metricas)
    pl["pred"] = predicciones(metricas)
    # Zapatillas, estado y equilibrio de carga (spec 0055); None si aún no se han sincronizado
    pl["material"] = metricas.get("material")
    pl["estado"] = metricas.get("estado_entrenamiento")
    pl["equilibrio"] = metricas.get("equilibrio_carga")
    return filas, detalles_actividades(filas, bd["detalles"]), pl
