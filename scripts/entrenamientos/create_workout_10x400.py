"""Crea en Garmin Connect el entrenamiento 10x400 m, lo programa y lo envía al reloj."""
from pathlib import Path
from garminconnect import Garmin
from garminconnect.workout import (RunningWorkout, WorkoutSegment, create_warmup_step,
                                   create_distance_interval_step, create_recovery_step,
                                   create_cooldown_step, create_repeat_group)

FECHA = "2026-11-30"
# Script de referencia (spec 0002): no toca Garmin salvo que se ejecute con --ejecutar
import sys
ROOT = Path(__file__).resolve().parents[2]  # raíz del proyecto, donde está .garmin_tokens
if "--ejecutar" not in sys.argv:
    sys.exit(f"{__doc__}\nScript de referencia: no se ha tocado Garmin.\n"
             f"Para ejecutarlo de verdad: .venv/Scripts/python.exe scripts/entrenamientos/{Path(__file__).name} --ejecutar")

api = Garmin()
api.login(str(ROOT / ".garmin_tokens"))

steps = [
    create_warmup_step(900.0, step_order=1),                       # 15 min calentamiento
    create_repeat_group(10, [
        create_distance_interval_step(400.0, step_order=1),        # 400 m rápidos
        create_recovery_step(90.0, step_order=2),                  # 90 s recuperación
    ], step_order=2, skip_last_rest_step=True),
    create_cooldown_step(600.0, step_order=3),                     # 10 min enfriamiento
]
w = RunningWorkout(
    workoutName="10x400m",
    estimatedDurationInSecs=900 + 10 * 100 + 9 * 90 + 600,
    workoutSegments=[WorkoutSegment(segmentOrder=1,
                                    sportType={"sportTypeId": 1, "sportTypeKey": "running"},
                                    workoutSteps=steps)],
)
res = api.upload_running_workout(w)
wid = res.get("workoutId")
print("Creado workoutId:", wid)
print("Programado:", api.schedule_workout(wid, FECHA))
print("Enviado al reloj:", api.push_workout_to_device(wid))
