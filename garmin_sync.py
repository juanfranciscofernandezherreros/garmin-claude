"""Descarga datos de Garmin Connect a ./data (incremental, idempotente).
Uso: python garmin_sync.py [--days N | --since AAAA-MM-DD]
Sin argumentos descarga desde el último día que hay en data/stats/ hasta hoy (mínimo 3 días,
porque Garmin completa los datos tarde; 90 días si no hay datos). Spec 0025."""
import argparse, json, re, sys, time, logging
from datetime import date, timedelta
from pathlib import Path
from garminconnect import Garmin

ROOT = Path(__file__).parent
TOKENS = ROOT / ".garmin_tokens"
DATA = ROOT / "data"
logging.basicConfig(filename=ROOT / "sync.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("sync")

DAILY = {
    "stats": "get_stats",
    "sleep": "get_sleep_data",
    "heart_rate": "get_heart_rates",
    "stress": "get_all_day_stress",
    "body_battery": "get_body_battery",
    "hrv": "get_hrv_data",
    "spo2": "get_spo2_data",
    "respiration": "get_respiration_data",
    "steps": "get_steps_data",
    "training_readiness": "get_training_readiness",
}


def ultimo_dia():
    """Último día descargado: el AAAA-MM-DD.json más reciente de data/stats/, o None."""
    fechas = [f.stem for f in (DATA / "stats").glob("*.json") if re.fullmatch(r"\d{4}-\d{2}-\d{2}", f.stem)]
    return date.fromisoformat(max(fechas)) if fechas else None


def dias_a_sincronizar(today, ultimo, minimo=3, primera=90):
    """Días a descargar (hoy incluido) para cubrir desde el último día descargado hasta hoy."""
    if ultimo is None:
        return primera
    return max(minimo, (today - ultimo).days + 1)


def save(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=None)
    ap.add_argument("--since", help="fecha YYYY-MM-DD de inicio")
    ap.add_argument("--activities-only", action="store_true")
    args = ap.parse_args()

    if not TOKENS.exists():
        sys.exit("No hay tokens. Ejecuta primero garmin_login.py")
    api = Garmin()
    api.login(str(TOKENS))

    today = date.today()
    days = args.days or dias_a_sincronizar(today, ultimo_dia())

    if args.since:
        days = (today - date.fromisoformat(args.since)).days + 1
    desde = (today - timedelta(days=days - 1)).isoformat()
    print(f"Sincronizando {days} días, desde {desde} hasta hoy", flush=True)
    log.info("Sync desde %s (%d días)", desde, days)
    for i in range(0 if args.activities_only else days):
        d = (today - timedelta(days=i)).isoformat()
        if days > 3 and i:
            time.sleep(0.3)  # recuperación larga: no saturar la API
        for folder, method in DAILY.items():
            try:
                save(DATA / folder / f"{d}.json", getattr(api, method)(d))
            except Exception as e:
                log.warning("%s %s: %s", folder, d, e)

    # Actividades (con detalle)
    start = (today - timedelta(days=days)).isoformat()
    try:
        acts = api.get_activities_by_date(start, today.isoformat())
        save(DATA / "activities" / "_index_latest.json", acts)
        for a in acts:
            f = DATA / "activities" / f"{a['activityId']}.json"
            if f.exists():
                continue
            try:
                a["_details"] = api.get_activity(a["activityId"])
            except Exception as e:
                log.warning("activity %s: %s", a["activityId"], e)
            save(f, a)
    except Exception as e:
        log.error("activities: %s", e)

    try:
        save(DATA / "profile" / "user_profile.json", api.get_user_profile())
        save(DATA / "profile" / "devices.json", api.get_devices())
    except Exception as e:
        log.warning("profile: %s", e)

    # Peso: último año de pesajes (báscula o registro manual en Garmin Connect)
    try:
        save(DATA / "weight" / "body_composition.json",
             api.get_body_composition((today - timedelta(days=365)).isoformat(), today.isoformat()))
    except Exception as e:
        log.warning("weight: %s", e)

    # Umbral de lactato (ritmo, FC y potencia): histórico de 2 años, la API admite tramos de 366 días como máximo
    try:
        lt = {"speed": [], "heart_rate": [], "power": []}
        end = today
        for _ in range(2):
            start_lt = end - timedelta(days=364)
            r = api.get_lactate_threshold(latest=False, start_date=start_lt, end_date=end)
            for k in lt:
                lt[k] += r.get(k) or []
            end = start_lt - timedelta(days=1)
        save(DATA / "lactate" / "lactate_threshold.json", lt)
    except Exception as e:
        log.warning("lactate: %s", e)

    # VO2 max (semanal) y predicciones de carrera (mensual + la de hoy): último año
    try:
        y0 = (today - timedelta(days=364)).isoformat()
        save(DATA / "performance" / "vo2max.json", api.get_max_metrics_range(y0, today.isoformat(), aggregation="weekly"))
        preds = api.get_race_predictions(y0, today.isoformat(), "monthly") or []
        preds.append(api.get_race_predictions())
        save(DATA / "performance" / "race_predictions.json", preds)
    except Exception as e:
        log.warning("performance: %s", e)

    log.info("Sync OK (%d días, desde %s)", days, desde)
    print(f"Sync OK ({days} días, desde {desde})")


if __name__ == "__main__":
    main()
