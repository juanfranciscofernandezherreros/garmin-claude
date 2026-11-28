"""Descarga el detalle de cada actividad (vueltas, zonas FC, series, gráficas) y lo guarda en Supabase.
Idempotente: solo las actividades a las que les falta. Uso: python garmin_details.py"""
import logging
import os
import sys
import time
from pathlib import Path

from garminconnect import Garmin

import datos_bd

ROOT = Path(__file__).parent
TOKENS = Path(os.environ.get("GARMINTOKENS") or ROOT / ".garmin_tokens")
logging.basicConfig(filename=ROOT / "sync.log", level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def main():
    with datos_bd.BD() as bd:
        pendientes = bd.sin_detalle()
        n = 0
        if pendientes:
            api = Garmin()
            api.login(str(TOKENS))
            calls = {
                "splits": api.get_activity_splits,
                "hr_zones": api.get_activity_hr_in_timezones,
                "exercise_sets": api.get_activity_exercise_sets,
                "series": lambda i: api.get_activity_details(i, maxchart=300, maxpoly=0),
                "weather": api.get_activity_weather,
            }
            for i, tipo in pendientes:
                d = {}
                for k, fn in calls.items():
                    if k == "exercise_sets" and "strength" not in tipo:
                        continue
                    try:
                        d[k] = fn(i)
                    except Exception as e:
                        logging.warning("detail %s %s: %s", i, k, e)
                    time.sleep(0.3)
                try:
                    bd.guardar_detalle(i, d)
                except datos_bd.ErrorBD:
                    raise
                except Exception as e:
                    logging.warning("detail %s: %s", i, e)
                    continue
                n += 1
                print(n, i, flush=True)
    logging.info("Details OK (%d nuevas)", n)
    print("Listo:", n, "nuevas")


if __name__ == "__main__":
    try:
        main()
    except datos_bd.ErrorBD as e:
        logging.error("Details: %s", e)
        sys.exit(f"Error: {e}")
