"""Descarga datos de Garmin Connect y los guarda en la base local (incremental, idempotente; specs 0041 y 0091).
Uso: python backend\\app\\cli\\garmin_sync.py [--days N | --since AAAA-MM-DD] [--borrar-eliminadas]
Sin argumentos descarga desde el último día guardado hasta hoy (mínimo 7 días,
porque Garmin completa los datos tarde; 90 días si no hay datos). Specs 0025 y 0051.
Además vuelve a pedir los datos diarios que falten en los últimos 90 días y actualiza las actividades
de los últimos 30 que hayan cambiado; las de los últimos 7 las vuelve a bajar completas siempre (spec 0069). Las borradas en Garmin solo se avisan; se borran de la base
únicamente con --borrar-eliminadas."""
import argparse, logging, sys, time
from pathlib import Path

if __package__ in (None, ""):  # ejecutado como fichero: backend/ en la ruta
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.config.settings import RAIZ
from app.integrations import garmin_auth, garmin_client
from app.repositories import garmin_data
from app.services import sync_service

TOKENS = garmin_auth.ruta_tokens()
logging.basicConfig(filename=RAIZ / "sync.log", level=logging.INFO,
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
        sys.exit("No hay tokens. Ejecuta primero backend\\app\\cli\\garmin_login.py")
    # Primero la base: sin ella no merece la pena pedir nada a Garmin
    try:
        bd = garmin_data.BD()
    except garmin_data.ErrorBD as e:
        log.error("Sync: %s", e)
        sys.exit(f"Error: {e}. No se ha descargado nada.")
    if not bd.candado_sync():  # spec 0103, D5: la nube puede estar sincronizando
        bd.cerrar()
        sys.exit("Ya se está sincronizando (en la nube o en otra ventana). No se ha descargado nada.")
    try:
        t0 = time.time()
        sync_service.sincronizar(bd, garmin_client.conectar(TOKENS), dias=args.days, desde_fecha=args.since,
                                 solo_actividades=args.activities_only, borrar=args.borrar_eliminadas, t0=t0)
    except sync_service.SincronizacionIncompleta:
        sys.exit("Error: ha fallado la lista de actividades de Garmin; lo demás se ha guardado. Vuelve a ejecutarla.")
    except garmin_data.ErrorBD as e:
        log.error("Sync interrumpida: %s", e)
        sys.exit(f"Error: {e}. La sincronización se ha interrumpido; vuelve a ejecutarla.")
    finally:
        bd.cerrar()


if __name__ == "__main__":
    main()
