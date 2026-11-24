"""Asigna las ASICS Novablast 4 a todas las carreras a pie desde su estreno (20/05/2026).
Crea la zapatilla en Garmin si no existe (límite 800 km) y la deja como predeterminada para correr."""
import json
import sys
from pathlib import Path

# Script de material (spec 0021): no toca Garmin salvo que se ejecute con --ejecutar
ROOT = Path(__file__).resolve().parents[2]  # raíz del proyecto, donde está .garmin_tokens
if "--ejecutar" not in sys.argv:
    sys.exit(f"{__doc__}\nScript de material: no se ha tocado Garmin.\n"
             f"Para ejecutarlo de verdad: .venv/Scripts/python.exe scripts/material/{Path(__file__).name} --ejecutar")

from garminconnect import Garmin  # noqa: E402

DESDE = "2026-05-20"
api = Garmin()
api.login(str(ROOT / ".garmin_tokens"))

pn = api.get_device_last_used()["userProfileNumber"]
existing = [g for g in api.get_gear(pn) if "novablast" in json.dumps(g).lower()]
if existing:
    uuid = existing[0]["uuid"]
    print("Ya existían, uso:", uuid)
else:
    g = api.create_gear("SHOES", "ASICS", "Novablast 4", "ASICS Novablast 4", DESDE,
                        max_usage_distance_km=800, activity_type_keys=["running"])
    uuid = g["uuid"]
    print("Creadas:", uuid)

acts = api.get_activities_by_date(DESDE, "2026-12-31", "running")
ya = {a["activityId"] for a in api.get_gear_activities(uuid)}
n = 0
for a in acts:
    if a["activityId"] in ya:
        continue
    api.add_gear_to_activity(uuid, a["activityId"])
    n += 1
print(f"Asignadas {n} actividades nuevas ({len(acts)} carreras a pie desde {DESDE})")

try:
    api.set_gear_default("running", uuid, True)
    print("Predeterminadas para correr: sí")
except Exception as e:
    print("No se pudieron poner por defecto:", e)

st = api.get_gear_stats(uuid)
print("Total en Garmin:", round(st.get("totalDistance", 0) / 1000, 1), "km,", st.get("totalActivities"), "actividades")
