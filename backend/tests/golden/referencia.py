r"""Referencia de equivalencia del dashboard (spec 0089, T015a). DATOS SINTÉTICOS, sin base ni Garmin.

Llama a dashboard_service.construir() sustituyendo solo las dos lecturas (datos y plan) por datos fabricados con la forma real y el plan ficticio de ci/plan_ficticio.json.
La salida se guarda en referencia.json: es la prueba de que el cálculo no cambia al trasladarlo.

  .\.venv\Scripts\python.exe backend\tests\golden\referencia.py          regenera referencia.json
"""
import copy
import contextlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

RAIZ = Path(__file__).resolve().parents[3]
for carpeta in (str(RAIZ), str(RAIZ / "backend")):
    if carpeta not in sys.path:
        sys.path.insert(0, carpeta)

SALIDA = Path(__file__).with_name("referencia.json")
PLAN_FICTICIO = RAIZ / "ci" / "plan_ficticio.json"
DIAS = [f"2026-11-{d:02d}" for d in range(25, 31)] + [f"2026-12-{d:02d}" for d in range(1, 8)]

SESIONES = ["bk_cycling", "bk_dif", "descanso", "e_activacion", "e_activacion_opcional", "e_fuerza", "e_funcional",
            "e_rectas", "e_regenerativo", "e_regenerativo_core", "e_rodaje", "end", "gym_L", "gym_alarma", "gym_intro",
            "hx_endurance", "hx_full", "hx_gap", "hx_soft", "hx_strong19", "hx_up", "l_bajadas", "l_bloque",
            "l_hidratacion", "l_ondulado", "l_tirada", "px", "px_zara", "q_pendiente", "q_sin_detalle", "r_otra",
            "str_semana", "x", "x_caminata"]
FRASES = ["gym_lite", "hx_full", "hx_full_dif", "hx_soft_carga", "hx_soft_carrera", "hx_soft_descarga", "rectas_defecto"]


def plan_sintetico():
    """El plan ficticio de ci/ completado con textos inventados para que pase la validación del dashboard."""
    plan = json.loads(PLAN_FICTICIO.read_text(encoding="utf-8"))
    plan.pop("_nota", None)
    for c in plan["carreras"]:
        c["provisional"] = 0
    for n, s in enumerate(plan["semanas"]):
        s["n"] = n
    obj = plan["textos"]["objetivo"]
    obj.update({"revision": "Revisión sintética.", "peso_plazo": "Plazo sintético.", "peso_ritmo": "Ritmo sintético."})
    tx = plan["textos"]
    tx.update({"fuerza_casa": [["Sentadilla", "3x10"]],
               "gimnasio": {"A": [["Press", "3x8"]], "B": [["Remo", "3x8"]], "L": [["Plancha", "3x30s"]]},
               "zara_km": [["5:30", "0:00", "0-5"]], "ritmos": [["Media", "5:30 /km"]],
               "ritmos_nota": "Nota sintética.", "claves": [["Clave", "Texto sintético."]],
               "frases": {f: "Frase sintética." for f in FRASES},
               "sesiones": {k: [["Título sintético", "Texto sintético."]] for k in SESIONES}})
    return plan


def _diario():
    from app.repositories.garmin_data import DIARIOS
    diario = {t: {} for t in DIARIOS}
    for i, f in enumerate(DIAS):
        diario["stats"][f] = {"totalSteps": 8000 + 300 * i, "dailyStepGoal": 10000,
                              "totalKilocalories": 2400 + 10 * i, "activeKilocalories": 500 + 5 * i,
                              "restingHeartRate": 48 + (i % 3), "bodyBatteryAtWakeTime": 60 + i,
                              "bodyBatteryHighestValue": 90, "bodyBatteryLowestValue": 20 + i,
                              "averageStressLevel": 25 + (i % 5)}
        diario["sleep"][f] = {"dailySleepDTO": {"sleepTimeSeconds": 26000 + 300 * i,
                                                "deepSleepSeconds": 4000, "remSleepSeconds": 5000,
                                                "sleepScores": {"overall": {"value": 75 + (i % 6)}}}}
        diario["hrv"][f] = {"hrvSummary": {"lastNightAvg": 55 + i, "weeklyAvg": 58, "status": "BALANCED",
                                           "baseline": {"balancedLow": 50, "balancedUpper": 70}}}
    return diario


def _actividades():
    base = {"activityType": {"typeKey": "running"}, "locationName": "Sintético",
            "vO2MaxValue": 50, "activityTrainingLoad": 120, "aerobicTrainingEffect": 3.1,
            "elevationGain": 12, "avgStrideLength": 110.5, "avgGroundContactTime": 245.0,
            "avgVerticalOscillation": 8.2, "avgVerticalRatio": 7.4}
    filas = [("1001", "2026-11-30 18:36:21", 4470, 1500, 150, 170, 3.1, 6.1),
             ("1002", "2026-12-02 20:02:24", 6110, 2100, 158, 178, 3.4, 5.6),
             ("1003", "2026-12-04 19:09:09", 6300, 2250, 152, 174, 3.0, 5.9),
             ("1004", "2026-12-05 10:10:35", 9020, 3300, 148, 165, 3.6, 6.3)]
    acts = []
    for i, (id_, inicio, dist, dur, fc, fcmax, te, ritmo) in enumerate(filas):
        a = {**base, "activityId": id_, "activityName": f"Carrera sintética {i + 1}", "startTimeLocal": inicio,
             "distance": dist, "duration": dur, "calories": 350 + i * 40, "averageHR": fc, "maxHR": fcmax,
             "averageSpeed": round(dist / dur, 3), "aerobicTrainingEffect": te,
             "fastestSplit_1000": 300 + i * 4, "fastestSplit_1609": 480 + i * 6, "fastestSplit_5000": 1350 + i * 10}
        acts.append(a)
    return acts


def _detalles():
    lap = lambda n, d, dur, fc: {"distance": d, "duration": dur, "averageHR": fc, "maxHR": fc + 12,
                                 "averageSpeed": round(d / dur, 3), "elevationGain": 2,
                                 "averageRunCadence": 170, "averagePower": 240}
    serie = {"metricDescriptors": [{"key": "sumDuration", "metricsIndex": 0}, {"key": "directHeartRate", "metricsIndex": 1},
                                   {"key": "directSpeed", "metricsIndex": 2}],
             "activityDetailMetrics": [{"metrics": [t * 10, 130 + t, 2.8 + (t % 4) / 10]} for t in range(60)]}
    det = {"splits": {"lapDTOs": [lap(k, 1000, 300 + k, 150 + k) for k in range(1, 5)]},
           "hr_zones": [{"zoneNumber": z, "secsInZone": 300 * z, "zoneLowBoundary": 110 + 10 * z} for z in range(1, 6)],
           "weather": {"temp": 50, "relativeHumidity": 70, "windSpeed": 9}, "series": serie}
    return {"1001": det, "1002": copy.deepcopy(det)}


def _metricas():
    return {"perfil": {"userData": {"weight": 70500, "lactateThresholdHeartRate": 170}},
            "lactato": {"speed": [{"from": "2026-11-20", "value": 35.5}], "heart_rate": [{"from": "2026-11-20", "value": 168}],
                        "power": [{"from": "2026-11-20", "value": 290}]},
            "vo2max": [{"generic": {"calendarDate": "2026-12-01", "vo2MaxPreciseValue": 50.2}}],
            "predicciones": [{"calendarDate": "2026-12-01", "time5K": 1320, "time10K": 2800,
                              "timeHalfMarathon": 6200, "timeMarathon": 13200}],
            "dispositivos": None, "composicion": None, "material": None, "estado_entrenamiento": None,
            "equilibrio_carga": None}


def componer(bd, plan):
    """La salida del servicio del dashboard ({D, X, PL}) con estas dos lecturas."""
    from app.repositories import training_plan
    from app.services import dashboard_service
    filas, detalle, pl = dashboard_service.construir(
        datos=SimpleNamespace(leer_todo=lambda: bd),
        plan=SimpleNamespace(leer=lambda: plan, es_valido=training_plan.es_valido, resolver=training_plan.resolver))
    return {"D": filas, "X": detalle, "PL": pl}


HOY = "2026-12-08"  # el día en que se guardó la referencia: sin esto, «hoy» cambia la salida cada día


@contextlib.contextmanager
def _hoy_fijo():
    """date.today() del cálculo del entrenador devuelve HOY mientras se compone la referencia."""
    from datetime import date as _date
    from unittest import mock

    class FechaFija(_date):
        @classmethod
        def today(cls):
            return cls.fromisoformat(HOY)

    from app.domain.calculations import resumen
    with mock.patch.object(resumen, "date", FechaFija):
        yield


def construir_referencia():
    """Determinista: no depende de la hora ni de la base."""
    bd = {"actividades": _actividades(), "detalles": _detalles(), "diario": _diario(), "metricas": _metricas(),
          "pesos": {"garmin": {"2026-11-25": 71.0, "2026-12-01": 70.6}, "manual": {"2026-12-03": 70.4}},
          "bascula": [], "sync": None}
    with _hoy_fijo():
        salida = componer(bd, plan_sintetico())
    return json.loads(json.dumps(salida, ensure_ascii=False, sort_keys=True, default=str))


if __name__ == "__main__":
    datos = construir_referencia()
    SALIDA.write_text(json.dumps(datos, ensure_ascii=False, sort_keys=True, indent=1) + "\n", encoding="utf-8")
    print(f"referencia escrita: {SALIDA.name} ({len(datos['D'])} actividades, {len(datos['X'])} con detalle)")
