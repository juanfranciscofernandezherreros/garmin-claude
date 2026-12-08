"""Descarga el detalle de cada actividad (vueltas, zonas FC, series, gráficas) y lo guarda en la base elegida en .env (Supabase o local, spec 0088).
Idempotente: solo pide los apartados que faltan (spec 0051). Uso: python garmin_details.py"""
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "backend"))

import datos_bd
from app.integrations import garmin_auth, garmin_client
from app.services import sync_service
from app.services.sync_service import APARTADOS, apartados, bajar_detalle, incompletos

TOKENS = garmin_auth.ruta_tokens()
logging.basicConfig(filename=ROOT / "sync.log", level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def main():
    with datos_bd.BD() as bd:
        n = sync_service.completar_detalles(bd, lambda: garmin_client.conectar(TOKENS))
    logging.info("Details OK (%d completadas)", n)
    print("Listo:", n, "completadas")


if __name__ == "__main__":
    try:
        main()
    except datos_bd.ErrorBD as e:
        logging.error("Details: %s", e)
        sys.exit(f"Error: {e}")
