"""Descarga el detalle de cada actividad (vueltas, zonas FC, series, gráficas) y lo guarda en la base elegida en .env (Supabase o local, spec 0088).
Idempotente: solo pide los apartados que faltan (spec 0051). Uso: python garmin_details.py"""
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


APARTADOS = ("splits", "hr_zones", "exercise_sets", "series", "weather")


def apartados(tipo):
    """Los apartados que debe tener el detalle de una actividad de ese tipo."""
    return [k for k in APARTADOS if k != "exercise_sets" or "strength" in tipo]


def bajar_detalle(api, i, claves):
    """Pide a Garmin esos apartados. El que falla no aparece en el resultado: se reintenta otro día."""
    calls = {
        "splits": "get_activity_splits",
        "hr_zones": "get_activity_hr_in_timezones",
        "exercise_sets": "get_activity_exercise_sets",
        "series": "get_activity_details",
        "weather": "get_activity_weather",
    }
    d = {}
    for k in claves:
        try:
            extra = {"maxchart": 300, "maxpoly": 0} if k == "series" else {}
            d[k] = getattr(api, calls[k])(i, **extra)
        except Exception as e:
            logging.warning("detail %s %s: %s", i, k, e)
        time.sleep(0.3)
    return d


def incompletos(filas):
    """(id, apartados que faltan) a partir de BD.claves_detalle()."""
    for i, tipo, tiene in filas:
        faltan = [k for k in apartados(tipo) if k not in tiene]
        if faltan:
            yield i, faltan


def main():
    with datos_bd.BD() as bd:
        pendientes = list(incompletos(bd.claves_detalle()))
        n = 0
        if pendientes:
            api = Garmin()
            api.login(str(TOKENS))
            for i, faltan in pendientes:
                d = bajar_detalle(api, i, faltan)
                if not d:
                    continue
                try:
                    bd.guardar_detalle(i, d)
                except datos_bd.ErrorBD:
                    raise
                except Exception as e:
                    logging.warning("detail %s: %s", i, e)
                    continue
                n += 1
                print(n, i, flush=True)
    logging.info("Details OK (%d completadas)", n)
    print("Listo:", n, "completadas")


if __name__ == "__main__":
    try:
        main()
    except datos_bd.ErrorBD as e:
        logging.error("Details: %s", e)
        sys.exit(f"Error: {e}")
