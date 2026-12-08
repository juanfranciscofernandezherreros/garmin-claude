"""Login interactivo (una sola vez). Pide email/contraseña/MFA en la Terminal
y guarda solo los tokens en .garmin_tokens (la contraseña NO se guarda)."""
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "backend"))

from app.integrations import garmin_auth

garmin_auth.iniciar_sesion_interactiva(ROOT / ".garmin_tokens")
