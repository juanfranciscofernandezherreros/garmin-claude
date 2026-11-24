"""Plan de carrera de Zara 10K (22/11/2026) km a km según las cotas oficiales publicadas por ABC (20/11/2026):
salida 718 m, meta 574 m. Km 1 -13 m, km 3 -15, km 4 -12, km 5-6 -14, km 7 -16, km 8 -38 (-3,8 %), km 10 +4.
Km 1-9 de 1000 m; km 10 partido en 600 m a ritmo + final abierto a tope (el GPS suele medir algo más de 10 km)."""
from pathlib import Path
from garminconnect import Garmin
from garminconnect.workout import (RunningWorkout, WorkoutSegment, ExecutableStep,
                                   create_distance_interval_step, pace_to_mps)

PACE = {"workoutTargetTypeId": 6, "workoutTargetTypeKey": "pace.zone", "displayOrder": 6}
KMS = [  # (min, s, descripción)
    (6, 0, "Km 1 Castellana-Cuzco-Alberto Alcocer-Padre Damian: -13 m, giros y gente"),
    (5, 42, "Km 2 Padre Damian-Paseo de la Habana: bajada"),
    (5, 38, "Km 3 Castellana-Nuevos Ministerios-San Juan de la Cruz: -15 m"),
    (5, 36, "Km 4 Castellana-Gregorio Maranon-Emilio Castelar: -12 m"),
    (5, 35, "Km 5 Colon-Recoletos: bajada suave"),
    (5, 34, "Km 6 Cibeles-Prado-Neptuno: bajada suave"),
    (5, 30, "Km 7 Neptuno-Atocha-Santa Maria de la Cabeza: -16 m"),
    (5, 18, "Km 8 Santa Maria de la Cabeza-Embajadores: -38 m (-3,8 %), el mas rapido"),
    (5, 28, "Km 9 Embajadores-Legazpi-Chopera"),
]
ANTERIORES = [1768933028]  # OBSOLETO: entrenamiento ya borrado, no reutilizar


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
for wid in ANTERIORES:
    try:
        api.delete_workout(wid)
        print("Borrado el anterior", wid)
    except Exception as e:
        print("No se pudo borrar", wid, e)

steps = []
for i, (m, s, desc) in enumerate(KMS, 1):
    st = create_distance_interval_step(1000.0, i, **rango(m, s))
    st.description = desc
    steps.append(st)
st = create_distance_interval_step(600.0, 10, **rango(5, 32))
st.description = "Km 10 Chopera-Yeserias: +4 m, repecho final. Aguanta"
steps.append(st)
steps.append(ExecutableStep(
    stepOrder=11, stepType={"stepTypeId": 3, "stepTypeKey": "interval", "displayOrder": 3},
    endCondition={"conditionTypeId": 1, "conditionTypeKey": "lap.button", "displayOrder": 1, "displayable": True},
    targetType={"workoutTargetTypeId": 1, "workoutTargetTypeKey": "no.target", "displayOrder": 1},
    description="Ultimos 400 m: a tope hasta la meta"))

w = RunningWorkout(workoutName="Zara 10K km a km", estimatedDurationInSecs=3353,
                   workoutSegments=[WorkoutSegment(segmentOrder=1, sportType={"sportTypeId": 1, "sportTypeKey": "running"},
                                                   workoutSteps=steps)])
wid = api.upload_running_workout(w)["workoutId"]
api.schedule_workout(wid, "2026-11-22")
print("Creado", wid, "· programado 22/11 · enviado a", [m["deviceName"] for m in api.push_workout_to_device(wid)])
