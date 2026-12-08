"""Credenciales de Garmin Connect (spec 0089, T025). El único sitio que sabe dónde están los tokens.

Los tokens no se leen ni se muestran aquí: solo se pasa su ruta a garminconnect. La contraseña no se guarda.
Nada de este módulo se expone por HTTP.
"""
import getpass
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]


def ruta_tokens():
    return Path(os.environ.get("GARMINTOKENS") or RAIZ / ".garmin_tokens")


def iniciar_sesion_interactiva(ruta=None):
    """Pide email, contraseña y MFA en la terminal y guarda solo los tokens."""
    from garminconnect import Garmin
    ruta = ruta or RAIZ / ".garmin_tokens"
    email = input("Email de Garmin Connect: ").strip()
    clave = getpass.getpass("Contraseña (no se muestra): ")
    api = Garmin(email, clave, prompt_mfa=lambda: input("Código MFA (si te lo pide): ").strip())
    api.login(str(ruta))
    print("Login correcto. Tokens guardados en", ruta)
