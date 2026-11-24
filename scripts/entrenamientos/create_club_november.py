"""Sustituye en Garmin los entrenamientos antiguos por las sesiones del club de noviembre.
Borra: 4x(300+800) suave (18/11) y 10x400m (2/12). Crea: 5x(300+500) el 18/11 y 5x1000 el 25/11."""
from pathlib import Path
from garminconnect import Garmin
from garminconnect.workout import (RunningWorkout, WorkoutSegment, create_warmup_step, create_cooldown_step,
                                   create_distance_interval_step, create_recovery_step, create_repeat_group,
                                   pace_to_mps)

PACE = {"workoutTargetTypeId": 6, "workoutTargetTypeKey": "pace.zone", "displayOrder": 6}
RUN = {"sportTypeId": 1, "sportTypeKey": "running"}


def t(slow, fast):
    return dict(target_type=PACE, target_value_one=pace_to_mps(*slow, "km"), target_value_two=pace_to_mps(*fast, "km"))


# Script de referencia (spec 0002): no toca Garmin salvo que se ejecute con --ejecutar
import sys
ROOT = Path(__file__).resolve().parents[2]  # raíz del proyecto, donde está .garmin_tokens
if "--ejecutar" not in sys.argv:
    sys.exit(f"{__doc__}\nScript de referencia: no se ha tocado Garmin.\n"
             f"Para ejecutarlo de verdad: .venv/Scripts/python.exe scripts/entrenamientos/{Path(__file__).name} --ejecutar")

api = Garmin()
api.login(str(ROOT / ".garmin_tokens"))

for wid in (1764253467, 1764242754):  # OBSOLETO: entrenamientos ya borrados, no reutilizar
    api.delete_workout(wid)
    print("Borrado:", wid)


def subir(nombre, fecha, bloque, dur):
    w = RunningWorkout(workoutName=nombre, estimatedDurationInSecs=dur, workoutSegments=[WorkoutSegment(
        segmentOrder=1, sportType=RUN,
        workoutSteps=[create_warmup_step(900.0, 1), bloque, create_cooldown_step(600.0, 3)])])
    wid = api.upload_running_workout(w)["workoutId"]
    api.schedule_workout(wid, fecha)
    dev = [m["deviceName"] for m in api.push_workout_to_device(wid)]
    print(f"Creado {nombre} ({wid}) para {fecha}, enviado a {dev}")


subir("Club 5x(300+500)", "2026-11-18", create_repeat_group(5, [
    create_distance_interval_step(300.0, 1, **t((5, 5), (4, 50))),
    create_recovery_step(90.0, 2),
    create_distance_interval_step(500.0, 3, **t((5, 30), (5, 15))),
    create_recovery_step(120.0, 4),
], step_order=2, skip_last_rest_step=True), 900 + 5 * (90 + 90 + 160 + 120) - 120 + 600)

subir("Club 5x1000", "2026-11-25", create_repeat_group(5, [
    create_distance_interval_step(1000.0, 1, **t((5, 45), (5, 35))),
    create_recovery_step(120.0, 2),
], step_order=2, skip_last_rest_step=True), 900 + 5 * (340 + 120) - 120 + 600)
