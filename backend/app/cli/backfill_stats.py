"""Descarga datos diarios de Garmin (estadísticas, sueño, VFC…) desde una fecha y los guarda en la base local.
Salta los días ya guardados, salvo los 3 últimos (Garmin los completa tarde).
Uso: python backend\\app\\cli\\backfill_stats.py [YYYY-MM-DD] [tipo ...]   (por defecto: stats)
Ejemplo: python backend\\app\\cli\\backfill_stats.py 2026-06-01 sleep hrv"""
import sys
import time
from datetime import date, timedelta
from pathlib import Path

if __package__ in (None, ""):  # ejecutado como fichero: backend/ en la ruta
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.integrations import garmin_client
from app.repositories import garmin_data

METHODS = {"stats": "get_stats", "sleep": "get_sleep_data", "hrv": "get_hrv_data"}


def main():
    desde = date.fromisoformat(sys.argv[1] if len(sys.argv) > 1 else "2026-06-01")
    tipos = sys.argv[2:] or ["stats"]
    with garmin_data.BD() as bd:
        api = garmin_client.conectar()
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
                    except garmin_data.ErrorBD:
                        raise
                    except Exception as e:
                        print("fallo", tipo, d, e)
                d += timedelta(days=1)
            print(tipo, ": descargados", n, "días")


if __name__ == "__main__":
    try:
        main()
    except garmin_data.ErrorBD as e:
        sys.exit(f"Error: {e}")
