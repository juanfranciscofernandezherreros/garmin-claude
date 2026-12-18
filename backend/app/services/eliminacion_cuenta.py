"""Eliminación de la cuenta propia (spec 0106, T051).

Fase de datos (aquí, en la Lambda, con el contexto de la cuenta): `garmin.borrar_cuenta_propia()` marca la cuenta
«borrando» (ya no entra), borra todos sus datos sin regenerar historial y deja la marca de supresión. La fase del
proveedor y la final (quitar la cuenta interna y su vínculo) las hace el BFF (app/_lib/cuenta.mjs). Idempotente:
repetirla no reabre nada. La cuenta propietaria no se borra por autoservicio. Exige reautenticación reciente (BFF).
"""
from app.domain.errors import ReglaIncumplida
from app.domain.identidad import SoloPropietario, identidad_peticion
from app.repositories import cuentas

CONFIRMACION = "ELIMINAR MI CUENTA"


def eliminar(confirmacion):
    if confirmacion != CONFIRMACION:
        raise ReglaIncumplida(f"Para eliminar la cuenta escribe «{CONFIRMACION}».")
    identidad = identidad_peticion()
    if identidad is None or identidad.propietario:
        raise SoloPropietario("Esta cuenta no se puede eliminar desde aquí.")
    return {"estado": "borrando", "fase": cuentas.borrar_cuenta_propia()}
