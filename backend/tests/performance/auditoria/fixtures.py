"""Datos inventados y reproducibles para las mediciones (spec 0096, T006).

`generar(n, semilla, hoy)` da las filas de todas las tablas; `cargar(instancia, conjunto)` las mete en la base
desechable y hace ANALYZE. Mismo tamaño, semilla y fecha dan el mismo hash. DATOS INVENTADOS.
"""
import hashlib
import json
import math
import random
from datetime import date, timedelta

from backend.tests.golden import referencia

from .aislamiento import OTRO, USUARIO

TAMANOS = (100, 500, 2500, 5000, 20000)
# Días de datos diarios, notas y comidas que acompañan a cada tamaño
DIAS_DE = {100: 90, 500: 365, 2500: 1095, 5000: 1825, 20000: 3650}
TIPOS = (("running", 55), ("cycling", 15), ("strength_training", 15), ("walking", 10), ("hiking", 5))
PUNTOS_SERIE = 300  # lo que pide la sincronización (maxchart=300)
PUNTOS_DIA = 96     # una muestra cada 15 minutos


def dias_de(n):
    return DIAS_DE.get(n) or max(30, min(3650, n))


def _actividad(azar, ident, dia, tipo):
    duracion = azar.randint(1200, 6000)
    velocidad = {"running": 2.9, "cycling": 6.5, "walking": 1.4, "hiking": 1.1, "strength_training": 0}[tipo]
    velocidad = round(velocidad * azar.uniform(0.85, 1.15), 3)
    distancia = round(velocidad * duracion, 1)
    fc = azar.randint(115, 165)
    a = {"activityId": ident, "activityName": f"Actividad inventada {ident}",
         "activityType": {"typeKey": tipo}, "locationName": "Sintético",
         "startTimeLocal": f"{dia.isoformat()} {azar.randint(6, 21):02d}:{azar.randint(0, 59):02d}:00",
         "duration": duracion, "calories": azar.randint(150, 900), "averageHR": fc, "maxHR": fc + azar.randint(8, 25),
         "activityTrainingLoad": azar.randint(30, 220), "aerobicTrainingEffect": round(azar.uniform(1.5, 4.5), 1)}
    if distancia:
        a.update(distance=distancia, averageSpeed=velocidad, elevationGain=azar.randint(0, 250))
    if tipo == "running":
        a.update(vO2MaxValue=azar.randint(45, 55), avgStrideLength=round(azar.uniform(95, 125), 1),
                 avgGroundContactTime=round(azar.uniform(220, 280), 1), avgVerticalOscillation=round(azar.uniform(7, 10), 1),
                 avgVerticalRatio=round(azar.uniform(6, 9), 1), fastestSplit_1000=azar.randint(260, 340),
                 fastestSplit_1609=azar.randint(430, 560), fastestSplit_5000=azar.randint(1300, 1750))
    return a


def _detalle(azar, a):
    tipo, duracion = a["activityType"]["typeKey"], a["duration"]
    fc = a["averageHR"]
    vueltas = max(1, min(20, int(a.get("distance", 0) // 1000)))
    lap = lambda: {"distance": 1000, "duration": azar.randint(280, 420), "averageHR": fc + azar.randint(-8, 8),
                   "maxHR": fc + 15, "averageSpeed": round(azar.uniform(2.4, 3.6), 3), "elevationGain": azar.randint(0, 20),
                   "averageRunCadence": azar.randint(160, 180), "averagePower": azar.randint(200, 300)}
    paso = duracion / PUNTOS_SERIE
    base = a.get("averageSpeed", 0)
    serie = {"metricDescriptors": [{"key": "sumDuration", "metricsIndex": 0}, {"key": "directHeartRate", "metricsIndex": 1},
                                   {"key": "directSpeed", "metricsIndex": 2}],
             "activityDetailMetrics": [{"metrics": [round(t * paso, 1), fc + int(8 * math.sin(t / 15)),
                                                    round(base * azar.uniform(0.9, 1.1), 3)]} for t in range(PUNTOS_SERIE)]}
    d = {"splits": {"lapDTOs": [lap() for _ in range(vueltas)]},
         "hr_zones": [{"zoneNumber": z, "secsInZone": duracion // 5, "zoneLowBoundary": 100 + 12 * z} for z in range(1, 6)],
         "weather": {"temp": azar.randint(30, 80), "relativeHumidity": azar.randint(30, 90), "windSpeed": azar.randint(0, 15)},
         "series": serie}
    if tipo == "strength_training":
        d["exercise_sets"] = {"exerciseSets": [{"setType": "ACTIVE", "repetitionCount": 10, "weight": 20000,
                                                "duration": 40, "exercises": [{"category": "SQUAT", "name": None}]}
                                               for _ in range(12)]}
    return d


def _diario(azar, hoy, dias):
    muestras = lambda base, margen: [[i * 900000, base + azar.randint(-margen, margen)] for i in range(PUNTOS_DIA)]
    filas = []
    for k in range(dias):
        f = (hoy - timedelta(days=k)).isoformat()
        datos = {
            "stats": {"totalSteps": azar.randint(3000, 18000), "dailyStepGoal": 10000,
                      "totalKilocalories": azar.randint(2000, 3200), "activeKilocalories": azar.randint(200, 1100),
                      "restingHeartRate": azar.randint(45, 55), "bodyBatteryAtWakeTime": azar.randint(40, 90),
                      "bodyBatteryHighestValue": 90, "bodyBatteryLowestValue": azar.randint(10, 40),
                      "averageStressLevel": azar.randint(15, 45)},
            "sleep": {"dailySleepDTO": {"sleepTimeSeconds": azar.randint(20000, 32000), "deepSleepSeconds": 4000,
                                        "remSleepSeconds": 5000,
                                        "sleepScores": {"overall": {"value": azar.randint(55, 90)}}}},
            "hrv": {"hrvSummary": {"lastNightAvg": azar.randint(45, 75), "weeklyAvg": 58, "status": "BALANCED",
                                   "baseline": {"balancedLow": 50, "balancedUpper": 70}}},
            "heart_rate": {"heartRateValues": muestras(70, 20)},
            "stress": {"stressValuesArray": muestras(30, 20)},
            "body_battery": [{"bodyBatteryValuesArray": muestras(55, 30)}],
            "spo2": {"averageSpO2": azar.randint(93, 98)},
            "respiration": {"avgWakingRespirationValue": azar.randint(12, 17)},
            "steps": [{"steps": azar.randint(0, 600)} for _ in range(PUNTOS_DIA)],
            "training_readiness": [{"score": azar.randint(30, 95)}],
        }
        filas += [{"fecha": f, "tipo": t, "datos": v} for t, v in datos.items()]
    return filas


def _plan(hoy):
    """El plan sintético de las pruebas, con 18 semanas alrededor de hoy."""
    plan = referencia.plan_sintetico()
    modelo = plan["semanas"]
    lunes = hoy - timedelta(days=hoy.weekday() + 7)
    plan["semanas"] = [{**modelo[i % len(modelo)], "n": i, "lunes": (lunes + timedelta(days=7 * i)).isoformat(),
                        "carrera": ""} for i in range(18)]
    for i, carrera in enumerate(plan["carreras"]):
        carrera["fecha"] = (hoy + timedelta(days=30 + i)).isoformat()
        carrera["nombre"] = "Media de prueba"
    plan["detalle"] = {str(i): [["Paso inventado", "Texto inventado."]] for i in range(18)}
    plan["dias"] = {(hoy + timedelta(days=k)).isoformat():
                    {"t": "r", "label": "Rodaje inventado", "km": 8, "w": (hoy + timedelta(days=k) - lunes).days // 7}
                    for k in range(30)}
    plan["textos"]["bloques"] = [{"desde": lunes.isoformat(), "hasta": (lunes + timedelta(days=125)).isoformat(),
                                  "nombre": "Bloque inventado", "texto": "Texto."}]
    plan["textos"]["articulos"] = [{
        "id": "prueba", "titulo": "Artículo inventado", "fecha": hoy.isoformat(), "resumen": "Relleno.",
        "bloques": [{"tipo": "parrafo", "texto": "Párrafo inventado."},
                    {"tipo": "fechas", "titulo": "Series inventadas", "buscar": "series", "desde": hoy.isoformat()}]}]
    plan["textos"]["sin_deficit"] = [{"desde": hoy.isoformat(), "hasta": hoy.isoformat(), "motivo": "prueba"}]
    return plan


def filas_plan(plan):
    filas = [{"seccion": "carreras", "clave": f"{c['fecha']} {c['nombre']}", "datos": c} for c in plan["carreras"]]
    filas += [{"seccion": "semanas", "clave": str(s["n"]), "datos": s} for s in plan["semanas"]]
    for seccion in ("detalle", "dias", "textos"):
        filas += [{"seccion": seccion, "clave": k, "datos": v} for k, v in plan[seccion].items()]
    return filas


def generar(n, semilla=96, hoy=None):
    hoy = hoy or date.today()
    azar = random.Random(f"{semilla}:{n}")
    dias = dias_de(n)
    tipos = [t for t, peso in TIPOS for _ in range(peso)]
    actividades = []
    for i in range(n):
        dia = hoy - timedelta(days=(n - 1 - i) * dias // n)
        a = _actividad(azar, 100000 + i, dia, azar.choice(tipos))
        # El detalle va ya serializado: con 20.000 actividades, como objetos no cabría en memoria
        actividades.append({"id": a["activityId"], "datos": a,
                            "detalle": json.dumps(_detalle(azar, a), ensure_ascii=False, separators=(",", ":"))})
    semanas = range(0, dias, 7)
    metricas = referencia._metricas()
    metricas["predicciones"] = [{"calendarDate": (hoy - timedelta(days=k)).isoformat(), "time5K": 1320, "time10K": 2800,
                                 "timeHalfMarathon": 6200, "timeMarathon": 13200} for k in range(min(dias, 365))]
    metricas["vo2max"] = [{"generic": {"calendarDate": (hoy - timedelta(days=k)).isoformat(), "vo2MaxPreciseValue": 50.2}}
                          for k in range(min(dias, 365))]
    return {
        "n": n, "semilla": semilla, "hoy": hoy.isoformat(),
        "actividades": actividades,
        "diario": _diario(azar, hoy, dias),
        "metricas": [{"nombre": k, "datos": v} for k, v in metricas.items() if v is not None],
        "pesos": [{"fecha": (hoy - timedelta(days=k)).isoformat(), "origen": "garmin",
                   "kg": round(70 + azar.uniform(-2, 2), 1)} for k in semanas],
        "bascula": [{"fecha": (hoy - timedelta(days=k)).isoformat(), "peso": round(70 + azar.uniform(-2, 2), 2),
                     "grasa": round(azar.uniform(14, 18), 1)} for k in semanas],
        "plan": filas_plan(_plan(hoy)),
        "notas": [{"fecha": (hoy - timedelta(days=k)).isoformat(), "texto": f"Nota inventada {k}"} for k in semanas],
        "comidas": [{"fecha": (hoy - timedelta(days=k)).isoformat(), "momento": 1 + k % 6,
                     "texto": f"Comida inventada {k}"} for k in range(min(dias, 365))],
    }


TABLAS = ("actividades", "diario", "metricas", "pesos", "bascula", "plan", "notas", "comidas")


def manifiesto(conjunto):
    """Lo que identifica el conjunto, sin su contenido."""
    resumen = hashlib.sha256()
    for tabla in TABLAS:
        for fila in conjunto[tabla]:  # fila a fila, para no duplicar en memoria el conjunto grande
            resumen.update(json.dumps(fila, ensure_ascii=False, sort_keys=True).encode("utf-8"))
    tipos = {}
    for a in conjunto["actividades"]:
        t = a["datos"]["activityType"]["typeKey"]
        tipos[t] = tipos.get(t, 0) + 1
    return {"actividades_n": conjunto["n"], "semilla": conjunto["semilla"], "fecha_referencia": conjunto["hoy"],
            "hash": resumen.hexdigest(), "filas": {t: len(conjunto[t]) for t in TABLAS},
            "tipos": dict(sorted(tipos.items())), "puntos_por_serie": PUNTOS_SERIE}


_INSERTAR = {
    "actividades": (
        "INSERT INTO garmin.actividades (user_id, id, inicio, tipo, nombre, distancia_m, duracion_s, fc_media, calorias, datos, detalle) "
        "SELECT :u, (x->>'id')::bigint, (x->'datos'->>'startTimeLocal')::timestamp, x->'datos'->'activityType'->>'typeKey', "
        "x->'datos'->>'activityName', (x->'datos'->>'distance')::float8, (x->'datos'->>'duration')::float8, "
        "(x->'datos'->>'averageHR')::float8, (x->'datos'->>'calories')::float8, x->'datos', (x->>'detalle')::jsonb "
        "FROM jsonb_array_elements(CAST(:j AS jsonb)) x"),
    "diario": "INSERT INTO garmin.diario (user_id, fecha, tipo, datos) SELECT :u, (x->>'fecha')::date, x->>'tipo', x->'datos' "
              "FROM jsonb_array_elements(CAST(:j AS jsonb)) x",
    "metricas": "INSERT INTO garmin.metricas (user_id, nombre, datos) SELECT :u, x->>'nombre', x->'datos' "
                "FROM jsonb_array_elements(CAST(:j AS jsonb)) x",
    "pesos": "INSERT INTO garmin.pesos (user_id, fecha, origen, kg) SELECT :u, (x->>'fecha')::date, x->>'origen', (x->>'kg')::numeric "
             "FROM jsonb_array_elements(CAST(:j AS jsonb)) x",
    "bascula": "INSERT INTO garmin.bascula (user_id, fecha, peso, grasa) SELECT :u, (x->>'fecha')::date, (x->>'peso')::numeric, "
               "(x->>'grasa')::numeric FROM jsonb_array_elements(CAST(:j AS jsonb)) x",
    "plan": "INSERT INTO garmin.plan (user_id, seccion, clave, datos) SELECT :u, x->>'seccion', x->>'clave', x->'datos' "
            "FROM jsonb_array_elements(CAST(:j AS jsonb)) x",
    "notas": "INSERT INTO garmin.notas (user_id, fecha, texto) SELECT :u, (x->>'fecha')::date, x->>'texto' "
             "FROM jsonb_array_elements(CAST(:j AS jsonb)) x",
    "comidas": "INSERT INTO garmin.comidas (user_id, fecha, momento, texto) SELECT :u, (x->>'fecha')::date, "
               "(x->>'momento')::smallint, x->>'texto' FROM jsonb_array_elements(CAST(:j AS jsonb)) x",
}
LOTE = 250


def vaciar(con):
    con.run("TRUNCATE " + ", ".join(f"garmin.{t}" for t in (*TABLAS, "cargas", "plan_historial")))


def cargar(instancia, conjunto):
    """Deja en la base exactamente este conjunto para el usuario de prueba (y unas pocas filas de otro)."""
    instancia.verificar()
    con = instancia.conectar()
    try:
        ids = {nombre: i for i, nombre in con.run("SELECT id, username FROM garmin.users")}
        vaciar(con)
        for tabla in TABLAS:
            filas = conjunto[tabla]
            for i in range(0, len(filas), LOTE):
                con.run(_INSERTAR[tabla], u=ids[USUARIO], j=json.dumps(filas[i:i + LOTE], ensure_ascii=False))
        con.run("INSERT INTO garmin.notas (user_id, fecha, texto) VALUES (:u, CAST(:f AS DATE), 'Nota de otro usuario')",
                u=ids[OTRO], f=conjunto["hoy"])
        con.run("INSERT INTO garmin.cargas (user_id, filas, segundos) VALUES (:u, CAST('{}' AS jsonb), 1)", u=ids[USUARIO])
        con.run("ANALYZE")
    finally:
        con.close()
