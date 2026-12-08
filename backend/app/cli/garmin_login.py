"""Login interactivo (una sola vez). Pide email/contraseña/MFA en la Terminal
y guarda solo los tokens en .garmin_tokens (la contraseña NO se guarda)."""
import sys
from pathlib import Path

if __package__ in (None, ""):  # ejecutado como fichero: backend/ en la ruta
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.config.settings import RAIZ
from app.integrations import garmin_auth

if __name__ == "__main__":
    garmin_auth.iniciar_sesion_interactiva(RAIZ / ".garmin_tokens")
