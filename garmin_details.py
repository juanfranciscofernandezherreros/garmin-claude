"""Descarga el detalle de cada actividad (vueltas, zonas FC, series, gráficas) a data/activity_detail/.
Idempotente: salta las ya descargadas. Uso: python garmin_details.py"""
import json, time, logging
from pathlib import Path
from garminconnect import Garmin

ROOT = Path(__file__).parent
OUT = ROOT / "data/activity_detail"
OUT.mkdir(parents=True, exist_ok=True)
logging.basicConfig(filename=ROOT / "sync.log", level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

api = Garmin()
api.login(str(ROOT / ".garmin_tokens"))

CALLS = {
    "splits": lambda i: api.get_activity_splits(i),
    "hr_zones": lambda i: api.get_activity_hr_in_timezones(i),
    "exercise_sets": lambda i: api.get_activity_exercise_sets(i),
    "series": lambda i: api.get_activity_details(i, maxchart=300, maxpoly=0),
    "weather": lambda i: api.get_activity_weather(i),
}

acts = json.loads((ROOT / "data/activities/_index_latest.json").read_text(encoding="utf-8"))
n = 0
for a in acts:
    i = a["activityId"]
    f = OUT / f"{i}.json"
    if f.exists():
        continue
    d = {}
    for k, fn in CALLS.items():
        if k == "exercise_sets" and "strength" not in a["activityType"]["typeKey"]:
            continue
        try:
            d[k] = fn(i)
        except Exception as e:
            logging.warning("detail %s %s: %s", i, k, e)
        time.sleep(0.3)
    f.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    n += 1
    print(n, i, flush=True)
logging.info("Details OK (%d nuevas)", n)
print("Listo:", n, "nuevas")
