"""Descarga el detalle de cada actividad (vueltas, zonas FC, series, gráficas) y lo guarda en la base local.
Idempotente: solo pide los apartados que faltan (spec 0051). Uso: python backend\\app\\cli\\garmin_details.py"""
import logging
import sys
from pathlib import Path

if __package__ in (None, ""):  # ejecutado como fichero: backend/ en la ruta
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.config.settings import RAIZ
from app.integrations import garmin_auth, garmin_client
from app.repositories import garmin_data
from app.services import sync_service

TOKENS = garmin_auth.ruta_tokens()
logging.basicConfig(filename=RAIZ / "sync.log", level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def main():
    with garmin_data.BD() as bd:
        if not bd.candado_sync():  # spec 0103, D5
            sys.exit("Ya se está sincronizando (en la nube o en otra ventana).")
        n = sync_service.completar_detalles(bd, lambda: garmin_client.conectar(TOKENS))
    logging.info("Details OK (%d completadas)", n)
    print("Listo:", n, "completadas")


if __name__ == "__main__":
    try:
        main()
    except garmin_data.ErrorBD as e:
        logging.error("Details: %s", e)
        sys.exit(f"Error: {e}")
