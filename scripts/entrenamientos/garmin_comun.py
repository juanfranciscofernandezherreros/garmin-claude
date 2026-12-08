"""Piezas comunes de los scripts de entrenamientos (spec 0012).

Un script de esta carpeta solo describe el entrenamiento; la protección, el login,
los ritmos objetivo y la secuencia subir → programar → enviar están aquí.

    from garmin_comun import proteger, conectar, rango, subir
    proteger(__doc__, __file__)        # sin --ejecutar sale sin tocar Garmin
    api = conectar()
    subir(api, "Nombre", "AAAA-MM-DD", pasos, duracion)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # raíz del proyecto, donde está .garmin_tokens

PACE = {"workoutTargetTypeId": 6, "workoutTargetTypeKey": "pace.zone", "displayOrder": 6}
RUN = {"sportTypeId": 1, "sportTypeKey": "running"}


def proteger(doc, fichero):
    """Sale sin tocar Garmin salvo que el script se lance con --ejecutar."""
    if "--ejecutar" not in sys.argv:
        sys.exit(f"{doc}\nScript de referencia: no se ha tocado Garmin.\n"
                 f"Para ejecutarlo de verdad: .venv/Scripts/python.exe scripts/entrenamientos/{Path(fichero).name} --ejecutar")


def conectar():
    """Cliente de Garmin con la sesión guardada en ROOT/.garmin_tokens (la crea backend/app/cli/garmin_login.py)."""
    from garminconnect import Garmin
    api = Garmin()
    api.login(str(ROOT / ".garmin_tokens"))
    return api


def ritmo(lento, rapido):
    """Ritmo objetivo entre dos ritmos (min, seg) por km. El lento es el límite inferior en m/s."""
    from garminconnect.workout import pace_to_mps
    return dict(target_type=PACE, target_value_one=pace_to_mps(*lento, "km"),
                target_value_two=pace_to_mps(*rapido, "km"))


def rango(m, s, d=5):
    """Ritmo objetivo centrado en m:s /km, ±d segundos."""
    t = m * 60 + s
    lento, rapido = t + d, t - d
    return ritmo((lento // 60, lento % 60), (rapido // 60, rapido % 60))


def borrar(api, ids):
    """Borra entrenamientos por id. Si uno falla, avisa y sigue."""
    for wid in ids:
        try:
            api.delete_workout(wid)
            print("Borrado:", wid)
        except Exception as e:
            print("No se pudo borrar", wid, e)


def subir(api, nombre, fecha, pasos, duracion):
    """Crea el entrenamiento de carrera, lo sube, lo programa en `fecha` y lo envía al reloj. Devuelve su id."""
    from garminconnect.workout import RunningWorkout, WorkoutSegment
    w = RunningWorkout(workoutName=nombre, estimatedDurationInSecs=int(duracion),
                       workoutSegments=[WorkoutSegment(segmentOrder=1, sportType=RUN, workoutSteps=pasos)])
    wid = api.upload_running_workout(w)["workoutId"]
    api.schedule_workout(wid, fecha)
    dev = [m["deviceName"] for m in api.push_workout_to_device(wid)]
    print(f"Creado {nombre} ({wid}) para {fecha}, enviado a {dev}")
    return wid
