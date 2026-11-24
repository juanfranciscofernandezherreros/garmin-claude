"""Crea 5x(300 m + 800 m) con ritmos objetivo basados en el historial, lo programa y lo envía al reloj."""
from pathlib import Path
from garminconnect import Garmin
from garminconnect.workout import (RunningWorkout, WorkoutSegment, create_warmup_step, create_cooldown_step,
                                   create_distance_interval_step, create_recovery_step, create_repeat_group,
                                   pace_to_mps)

FECHA = "2026-11-18"  # miércoles
PACE = {"workoutTargetTypeId": 6, "workoutTargetTypeKey": "pace.zone", "displayOrder": 6}


def target(slow, fast):  # (min, seg) por km; el ritmo lento es el límite inferior en m/s
    return dict(target_type=PACE, target_value_one=pace_to_mps(*slow, "km"), target_value_two=pace_to_mps(*fast, "km"))


# Script de referencia (spec 0002): no toca Garmin salvo que se ejecute con --ejecutar
import sys
ROOT = Path(__file__).resolve().parents[2]  # raíz del proyecto, donde está .garmin_tokens
if "--ejecutar" not in sys.argv:
    sys.exit(f"{__doc__}\nScript de referencia: no se ha tocado Garmin.\n"
             f"Para ejecutarlo de verdad: .venv/Scripts/python.exe scripts/entrenamientos/{Path(__file__).name} --ejecutar")

api = Garmin()
api.login(str(ROOT / ".garmin_tokens"))

ANTERIOR = 1764251340  # OBSOLETO: entrenamiento ya borrado, no reutilizar · versión intensa (5 rondas), se borra antes de crear la conservadora
api.delete_workout(ANTERIOR)
print("Borrado:", ANTERIOR)

rep = create_repeat_group(4, [
    create_distance_interval_step(300.0, 1, **target((5, 0), (4, 40))),    # 300 m a 4:40-5:00/km
    create_recovery_step(90.0, 2),                                          # 1:30 entre 300 y 800
    create_distance_interval_step(800.0, 3, **target((5, 30), (5, 10))),   # 800 m a 5:10-5:30/km
    create_recovery_step(120.0, 4),                                         # 2 min entre bloques
], step_order=2, skip_last_rest_step=True)

w = RunningWorkout(
    workoutName="4x(300+800) suave",
    estimatedDurationInSecs=900 + 4 * (87 + 90 + 254 + 120) - 120 + 600,
    workoutSegments=[WorkoutSegment(segmentOrder=1,
                                    sportType={"sportTypeId": 1, "sportTypeKey": "running"},
                                    workoutSteps=[create_warmup_step(900.0, 1), rep, create_cooldown_step(600.0, 3)])],
)
wid = api.upload_running_workout(w)["workoutId"]
print("Creado:", wid)
api.schedule_workout(wid, FECHA)
print("Programado:", FECHA)
print("Enviado a:", [m["deviceName"] for m in api.push_workout_to_device(wid)])
