"""Login interactivo (una sola vez). Pide email/contraseña/MFA en la Terminal
y guarda solo los tokens en .garmin_tokens (la contraseña NO se guarda)."""
import getpass
from pathlib import Path
from garminconnect import Garmin

TOKENS = Path(__file__).parent / ".garmin_tokens"

email = input("Email de Garmin Connect: ").strip()
password = getpass.getpass("Contraseña (no se muestra): ")
api = Garmin(email, password, prompt_mfa=lambda: input("Código MFA (si te lo pide): ").strip())
api.login(str(TOKENS))
print("Login correcto. Tokens guardados en", TOKENS)
