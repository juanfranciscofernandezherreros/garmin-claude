"""API personal de Garmin (spec 0107). Solo lee de Garmin y no abre la base.

Uso, desde la carpeta principal y con .venv:
  python backend\\app\\cli\\garmin_personal.py comprobar   # ¿conecta la clave? (actividades de 7 días, nada se guarda)
  python backend\\app\\cli\\garmin_personal.py formas      # nombres y tipos de los campos, nunca valores

La clave se lee de GARMIN_PERSONAL_API_KEY (.env); nunca se muestra."""
import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path

if __package__ in (None, ""):  # ejecutado como fichero: backend/ en la ruta
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.config.settings import RAIZ
from app.integrations import garmin_personal as gp

CARPETA_FORMAS = RAIZ / "specs" / "0107-api-personal-garmin" / "formas"


def cliente():
    return gp.ClientePersonal(gp.clave_configurada())


def comprobar(hoy=None):
    hoy = hoy or date.today()
    lista = cliente().actividades((hoy - timedelta(days=7)).isoformat(), hoy.isoformat()) or []
    print(f"Conexión correcta: {len(lista)} actividades en los últimos 7 días (no se ha guardado nada).")
    caduca = gp.caducidad_configurada()
    print(f"Caducidad de la clave: {caduca.isoformat()}." if caduca else
          f"Sin {gp.VARIABLE_CADUCA}: pon en .env la fecha en que caduca la clave (AAAA-MM-DD).")


def formas(hoy=None):
    """Un fichero JSON por endpoint con su estructura; los que fallan, con el código HTTP."""
    hoy = hoy or date.today()
    ayer, desde = (hoy - timedelta(days=1)).isoformat(), (hoy - timedelta(days=7)).isoformat()
    c = cliente()
    CARPETA_FORMAS.mkdir(parents=True, exist_ok=True)
    lista = c.actividades(desde, hoy.isoformat(), limite=5) or []
    ident = lista[0].get("activityId") if lista and isinstance(lista[0], dict) else None
    for nombre, pedir in gp.MUESTRAS.items():
        try:
            resultado = {"forma": gp.forma(pedir(c, ayer, desde, hoy.isoformat(), ident))}
        except gp.ErrorPersonal as e:
            resultado = {"error": type(e).__name__, "codigo": getattr(e, "codigo", None)}
        (CARPETA_FORMAS / f"{nombre}.json").write_text(json.dumps(resultado, indent=1, ensure_ascii=False),
                                                       encoding="utf-8")
        print(f"  {nombre}: {'error ' + str(resultado.get('codigo')) if 'error' in resultado else 'ok'}")
    print(f"Formas en {CARPETA_FORMAS} (sin valores; la carpeta no va a git).")


def main():
    ap = argparse.ArgumentParser(description="API personal de Garmin (spec 0107)")
    ap.add_argument("orden", choices=["comprobar", "formas"])
    orden = ap.parse_args().orden
    try:
        comprobar() if orden == "comprobar" else formas()
    except gp.ErrorPersonal as e:
        sys.exit(f"Error: {e}")


if __name__ == "__main__":
    main()
