"""Descarga datos diarios de Garmin (estadísticas, sueño, VFC…) desde una fecha y los guarda en Supabase.
Salta los días ya guardados, salvo los 3 últimos (Garmin los completa tarde).
Uso: python backfill_stats.py [YYYY-MM-DD] [tipo ...]   (por defecto: stats)
Ejemplo: python backfill_stats.py 2026-06-01 sleep hrv"""
import os
import sys
import time
from datetime import date, timedelta
from pathlib import Path

from garminconnect import Garmin

import datos_bd

ROOT = Path(__file__).parent
TOKENS = Path(os.environ.get("GARMINTOKENS") or ROOT / ".garmin_tokens")
METHODS = {"stats": "get_stats", "sleep": "get_sleep_data", "hrv": "get_hrv_data"}


def main():
    desde = date.fromisoformat(sys.argv[1] if len(sys.argv) > 1 else "2026-06-01")
    tipos = sys.argv[2:] or ["stats"]
    with datos_bd.BD() as bd:
        api = Garmin()
        api.login(str(TOKENS))
        hoy = date.today()
        for tipo in tipos:
            guardados = bd.dias_guardados(tipo)
            n, d = 0, desde
            while d <= hoy:
                if d.isoformat() not in guardados or (hoy - d).days < 3:
                    try:
                        bd.guardar_diario(d.isoformat(), tipo, getattr(api, METHODS[tipo])(d.isoformat()))
                        n += 1
                        time.sleep(0.2)
                    except datos_bd.ErrorBD:
                        raise
                    except Exception as e:
                        print("fallo", tipo, d, e)
                d += timedelta(days=1)
            print(tipo, ": descargados", n, "días")


if __name__ == "__main__":
    try:
        main()
    except datos_bd.ErrorBD as e:
        sys.exit(f"Error: {e}")
