"""Sustituye en Garmin el «Club 5x1000» del 25/11 por la versión progresiva: de 6:00 a 5:20 /km, 10 s más rápido cada serie."""
from pathlib import Path
from garminconnect import Garmin
from garminconnect.workout import (RunningWorkout, WorkoutSegment, create_warmup_step, create_cooldown_step,
                                   create_distance_interval_step, create_recovery_step, pace_to_mps)

PACE = {"workoutTargetTypeId": 6, "workoutTargetTypeKey": "pace.zone", "displayOrder": 6}
RUN = {"sportTypeId": 1, "sportTypeKey": "running"}
ANTERIOR = 1764317494  # OBSOLETO: entrenamiento ya borrado, no reutilizar · Club 5x1000 a 5:35–5:45
SERIES = [(6, 0), (5, 50), (5, 40), (5, 30), (5, 20)]
RECUP = 105.0  # 1:45 trotando


def rango(m, s, d=5):
    t = m * 60 + s
    lento, rapido = t + d, t - d
    return dict(target_type=PACE, target_value_one=pace_to_mps(lento // 60, lento % 60, "km"),
                target_value_two=pace_to_mps(rapido // 60, rapido % 60, "km"))


# Script de referencia (spec 0002): no toca Garmin salvo que se ejecute con --ejecutar
import sys
ROOT = Path(__file__).resolve().parents[2]  # raíz del proyecto, donde está .garmin_tokens
if "--ejecutar" not in sys.argv:
    sys.exit(f"{__doc__}\nScript de referencia: no se ha tocado Garmin.\n"
             f"Para ejecutarlo de verdad: .venv/Scripts/python.exe scripts/entrenamientos/{Path(__file__).name} --ejecutar")

api = Garmin()
api.login(str(ROOT / ".garmin_tokens"))
try:
    api.delete_workout(ANTERIOR)
    print("Borrado el anterior", ANTERIOR)
except Exception as e:
    print("No se pudo borrar", ANTERIOR, e)

steps, o = [create_warmup_step(900.0, 1)], 2
for i, (m, s) in enumerate(SERIES, 1):
    st = create_distance_interval_step(1000.0, o, **rango(m, s))
    st.description = f"Serie {i}: {m}:{s:02d} /km"
    steps.append(st)
    o += 1
    if i < len(SERIES):
        steps.append(create_recovery_step(RECUP, o))
        o += 1
steps.append(create_cooldown_step(600.0, o))

dur = 900 + sum(m * 60 + s for m, s in SERIES) + RECUP * (len(SERIES) - 1) + 600
w = RunningWorkout(workoutName="Club 5x1000 progresivo", estimatedDurationInSecs=int(dur),
                   workoutSegments=[WorkoutSegment(segmentOrder=1, sportType=RUN, workoutSteps=steps)])
wid = api.upload_running_workout(w)["workoutId"]
api.schedule_workout(wid, "2026-11-25")
print("Creado", wid, "· programado 25/11 · enviado a", [m["deviceName"] for m in api.push_workout_to_device(wid)])
