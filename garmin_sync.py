"""Descarga datos de Garmin Connect y los guarda en Supabase (incremental, idempotente; spec 0041).
Uso: python garmin_sync.py [--days N | --since AAAA-MM-DD]
Sin argumentos descarga desde el último día guardado en Supabase hasta hoy (mínimo 3 días,
porque Garmin completa los datos tarde; 90 días si no hay datos). Spec 0025."""
import argparse, os, sys, time, logging
from datetime import date, timedelta
from pathlib import Path
from garminconnect import Garmin

import datos_bd

ROOT = Path(__file__).parent
TOKENS = Path(os.environ.get("GARMINTOKENS") or ROOT / ".garmin_tokens")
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


def dias_a_sincronizar(today, ultimo, minimo=3, primera=90):
    """Días a descargar (hoy incluido) para cubrir desde el último día descargado hasta hoy."""
    if ultimo is None:
        return primera
    return max(minimo, (today - ultimo).days + 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=None)
    ap.add_argument("--since", help="fecha YYYY-MM-DD de inicio")
    ap.add_argument("--activities-only", action="store_true")
    args = ap.parse_args()

    if not TOKENS.exists():
        sys.exit("No hay tokens. Ejecuta primero garmin_login.py")
    # Primero Supabase: sin él no merece la pena pedir nada a Garmin
    try:
        bd = datos_bd.BD()
    except datos_bd.ErrorBD as e:
        log.error("Sync: %s", e)
        sys.exit(f"Error: {e}. No se ha descargado nada.")
    try:
        sincronizar(bd, args)
    except datos_bd.ErrorBD as e:
        log.error("Sync interrumpida: %s", e)
        sys.exit(f"Error: {e}. La sincronización se ha interrumpido; vuelve a ejecutarla.")
    finally:
        bd.cerrar()


def intentar(que, accion, nivel=logging.WARNING):
    """Un fallo suelto se anota y no para el resto; perder la base de datos, sí."""
    try:
        accion()
        return True
    except datos_bd.ErrorBD:
        raise
    except Exception as e:
        log.log(nivel, "%s: %s", que, e)
        return False


def sincronizar(bd, args):
    t0 = time.time()
    api = Garmin()
    api.login(str(TOKENS))

    today = date.today()
    days = args.days or dias_a_sincronizar(today, bd.ultimo_dia())

    if args.since:
        days = (today - date.fromisoformat(args.since)).days + 1
    desde = (today - timedelta(days=days - 1)).isoformat()
    print(f"Sincronizando {days} días, desde {desde} hasta hoy", flush=True)
    log.info("Sync desde %s (%d días)", desde, days)
    cuenta = {"diario": 0, "actividades_nuevas": 0}
    for i in range(0 if args.activities_only else days):
        d = (today - timedelta(days=i)).isoformat()
        if days > 3 and i:
            time.sleep(0.3)  # recuperación larga: no saturar la API
        for tipo, method in DAILY.items():
            cuenta["diario"] += intentar(f"{tipo} {d}", lambda: bd.guardar_diario(d, tipo, getattr(api, method)(d)))

    # Actividades: solo las nuevas; el detalle lo baja garmin_details.py
    def actividades():
        start = (today - timedelta(days=days)).isoformat()
        guardadas = bd.ids_actividades()
        for a in api.get_activities_by_date(start, today.isoformat()):
            if a["activityId"] in guardadas:
                continue
            try:
                a["_details"] = api.get_activity(a["activityId"])
            except Exception as e:
                log.warning("activity %s: %s", a["activityId"], e)
            cuenta["actividades_nuevas"] += intentar(f"activity {a['activityId']}", lambda: bd.guardar_actividad(a))

    intentar("activities", actividades, logging.ERROR)

    intentar("profile", lambda: bd.guardar_metrica("perfil", api.get_user_profile()))
    intentar("devices", lambda: bd.guardar_metrica("dispositivos", api.get_devices()))

    # Peso: último año de pesajes (báscula o registro manual en Garmin Connect)
    intentar("weight", lambda: bd.guardar_composicion(
        api.get_body_composition((today - timedelta(days=365)).isoformat(), today.isoformat())))

    # Umbral de lactato (ritmo, FC y potencia): histórico de 2 años, la API admite tramos de 366 días como máximo
    def lactato():
        lt = {"speed": [], "heart_rate": [], "power": []}
        end = today
        for _ in range(2):
            start_lt = end - timedelta(days=364)
            r = api.get_lactate_threshold(latest=False, start_date=start_lt, end_date=end)
            for k in lt:
                lt[k] += r.get(k) or []
            end = start_lt - timedelta(days=1)
        bd.guardar_metrica("lactato", lt)

    intentar("lactate", lactato)

    # VO2 max (semanal) y predicciones de carrera (mensual + la de hoy): último año
    def rendimiento():
        y0 = (today - timedelta(days=364)).isoformat()
        bd.guardar_metrica("vo2max", api.get_max_metrics_range(y0, today.isoformat(), aggregation="weekly"))
        preds = api.get_race_predictions(y0, today.isoformat(), "monthly") or []
        preds.append(api.get_race_predictions())
        bd.guardar_metrica("predicciones", preds)

    intentar("performance", rendimiento)

    intentar("cargas", lambda: bd.registrar_carga(cuenta, time.time() - t0))
    resumen = f"{cuenta['diario']} registros diarios, {cuenta['actividades_nuevas']} actividades nuevas"
    log.info("Sync OK (%d días, desde %s; %s)", days, desde, resumen)
    print(f"Sync OK ({days} días, desde {desde}): {resumen}")


if __name__ == "__main__":
    main()
