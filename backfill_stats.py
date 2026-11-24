"""Descarga datos diarios de Garmin (estadísticas, sueño, VFC…) a data/<carpeta>/ desde una fecha.
Salta los días ya descargados, salvo los 3 últimos (Garmin los completa tarde).
Uso: python backfill_stats.py [YYYY-MM-DD] [carpeta ...]   (por defecto: stats)
Ejemplo: python backfill_stats.py 2026-06-01 sleep hrv"""
import json, sys, time
from datetime import date, timedelta
from pathlib import Path
from garminconnect import Garmin

ROOT = Path(__file__).parent
METHODS = {"stats": "get_stats", "sleep": "get_sleep_data", "hrv": "get_hrv_data"}
desde = date.fromisoformat(sys.argv[1] if len(sys.argv) > 1 else "2026-06-01")
folders = sys.argv[2:] or ["stats"]

api = Garmin()
api.login(str(ROOT / ".garmin_tokens"))
hoy = date.today()
for folder in folders:
    out = ROOT / "data" / folder
    out.mkdir(parents=True, exist_ok=True)
    n, d = 0, desde
    while d <= hoy:
        f = out / f"{d.isoformat()}.json"
        if not f.exists() or (hoy - d).days < 3:
            try:
                f.write_text(json.dumps(getattr(api, METHODS[folder])(d.isoformat()), ensure_ascii=False),
                             encoding="utf-8")
                n += 1
                time.sleep(0.2)
            except Exception as e:
                print("fallo", folder, d, e)
        d += timedelta(days=1)
    print(folder, ": descargados", n, "días")
