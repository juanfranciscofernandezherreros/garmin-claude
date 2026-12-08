r"""Captura de referencia de las transformaciones de datos_dashboard.construir() con huecos y casos límite
(spec 0089, T015). DATOS SINTÉTICOS. Se ejecuta antes del traslado; el test compara después.

  .\.venv\Scripts\python.exe backend\tests\golden\capturar_datos.py
"""
import json
import sys
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parents[3]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from backend.tests.golden import referencia  # noqa: E402

SALIDA = Path(__file__).with_name("casos_datos.json")


def _act(id_, inicio, **extra):
    return {"activityId": id_, "activityName": f"Sintética {id_}", "startTimeLocal": inicio,
            "activityType": {"typeKey": "strength_training"}, **extra}


def _vacio():
    return {"actividades": [_act("1", "2026-12-01 10:00:00")], "detalles": {},
            "diario": {"stats": {}, "sleep": {}, "hrv": {}}, "metricas": {},
            "pesos": {"garmin": {}, "manual": {}}, "bascula": [], "sync": None}


def variantes():
    huecos = _vacio()
    huecos["actividades"] = [
        _act("1", "2026-12-01 10:00:00"),
        _act("2", "2026-12-03 10:00:00", distance=5000.126, duration=1500.555, averageSpeed=3.3325,
             fastestSplit_1000=299.5, fastestSplit_1609=None, avgStrideLength=101.005),
        _act("3", "2026-12-02 10:00:00"),
    ]
    larga = {"metricDescriptors": [{"key": "directHeartRate", "metricsIndex": 0}, {"key": "directSpeed", "metricsIndex": 1}],
             "activityDetailMetrics": [{"metrics": [100 + i % 50, None]} for i in range(500)]}
    huecos["detalles"] = {
        "1": {"splits": None, "hr_zones": None, "weather": {"temp": None}, "series": None,
              "exercise_sets": {"exerciseSets": [
                  {"setType": "REST", "duration": 60},
                  {"setType": "ACTIVE", "exercises": [{"name": None, "category": "SQUAT"}], "repetitionCount": 10,
                   "weight": 20000, "duration": 41.6},
                  {"setType": "ACTIVE", "exercises": [], "repetitionCount": None, "weight": None, "duration": None}]}},
        "2": {"splits": {"lapDTOs": [{}]}, "weather": {"temp": 14, "windSpeed": 3}, "series": larga,
              "exercise_sets": {"exerciseSets": None}},
    }
    huecos["diario"] = {
        "stats": {"2026-12-02": None, "2026-12-01": {"totalSteps": 0, "averageStressLevel": -1},
                  "2026-12-03": {"totalKilocalories": 1999.6, "averageStressLevel": 0},
                  "2026-12-04": {"restingHeartRate": 50}},
        "sleep": {"2026-12-01": {"dailySleepDTO": {"sleepTimeSeconds": 0, "sleepScores": None}}, "2026-12-03": None},
        "hrv": {"2026-12-01": {"hrvSummary": None}},
    }
    huecos["metricas"] = {
        "perfil": {"userData": {}},
        "lactato": {"speed": [{"from": "2026-11-20", "value": None}, {"from": "2026-10-01", "value": 31.23456}],
                    "heart_rate": [{"from": "2026-11-20", "value": 167.5}], "power": None},
        "vo2max": [None, {"generic": None}, {"generic": {"calendarDate": "2026-11-02", "vo2MaxValue": 49}},
                   {"generic": {"calendarDate": "2026-11-01", "vo2MaxPreciseValue": 0, "vo2MaxValue": 0}}],
        "predicciones": [None, {"calendarDate": "2026-11-02", "time5K": 1400},
                         {"calendarDate": "2026-11-02", "time5K": 1390}, {"calendarDate": None}],
        "material": {"zapatillas": []},
    }
    huecos["pesos"] = {"garmin": {"2026-12-02": 70.0, "2026-12-01": 70.2}, "manual": {"2026-12-02": 69.8}}
    huecos["bascula"] = None
    return {"vacio": _vacio(), "huecos": huecos}


def construir(bd):
    import datos_bd
    import datos_dashboard
    import plan_bd

    with mock.patch.object(datos_bd, "leer_todo", return_value=bd), \
            mock.patch.object(plan_bd, "leer", return_value=referencia.plan_sintetico()):
        s = datos_dashboard.construir()
    # Fuera el resumen del entrenador (coach.py) y la hora de lectura: no son transformaciones de datos
    s.pop("leido")
    s["PL"].pop("coach")
    return json.loads(json.dumps(s, ensure_ascii=False, default=str))


if __name__ == "__main__":
    casos = {nombre: {"bd": bd, "salida": construir(bd)} for nombre, bd in variantes().items()}
    SALIDA.write_text(json.dumps(casos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"casos escritos: {', '.join(casos)}")
