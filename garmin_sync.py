"""Descarga datos de Garmin Connect y los guarda en la base elegida en .env (Supabase o local, spec 0088; incremental, idempotente; spec 0041).
Uso: python garmin_sync.py [--days N | --since AAAA-MM-DD] [--borrar-eliminadas]
Sin argumentos descarga desde el último día guardado en Supabase hasta hoy (mínimo 7 días,
porque Garmin completa los datos tarde; 90 días si no hay datos). Specs 0025 y 0051.
Además vuelve a pedir los datos diarios que falten en los últimos 90 días y actualiza las actividades
de los últimos 30 que hayan cambiado; las de los últimos 7 las vuelve a bajar completas siempre (spec 0069). Las borradas en Garmin solo se avisan; se borran de Supabase
únicamente con --borrar-eliminadas."""
import argparse, logging, sys, time
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "backend"))

import datos_bd
from app.integrations import garmin_auth, garmin_client
from app.services import sync_service
from app.services.sync_service import (DAILY, VENTANA_ACTIVIDADES, VENTANA_HUECOS, VENTANA_REPASO, cambios, comparables,
                                       dias_a_sincronizar, entrenamiento, huecos, material)

TOKENS = garmin_auth.ruta_tokens()
logging.basicConfig(filename=ROOT / "sync.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("sync")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=None)
    ap.add_argument("--since", help="fecha YYYY-MM-DD de inicio")
    ap.add_argument("--activities-only", action="store_true")
    ap.add_argument("--borrar-eliminadas", action="store_true",
                    help="borrar de la base las actividades del periodo que ya no están en Garmin")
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
        t0 = time.time()
        sync_service.sincronizar(bd, garmin_client.conectar(TOKENS), dias=args.days, desde_fecha=args.since,
                                 solo_actividades=args.activities_only, borrar=args.borrar_eliminadas, t0=t0)
    except datos_bd.ErrorBD as e:
        log.error("Sync interrumpida: %s", e)
        sys.exit(f"Error: {e}. La sincronización se ha interrumpido; vuelve a ejecutarla.")
    finally:
        bd.cerrar()


if __name__ == "__main__":
    main()
