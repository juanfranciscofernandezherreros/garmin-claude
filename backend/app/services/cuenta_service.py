"""Vínculo de identidad y comprobación de la cuenta de cada petición (spec 0106, T016 y T017).

La identidad de la petición la fija la entrada de Lambda a partir del evento privado del BFF; aquí se comprueba contra
la base que la cuenta existe, está activa y tiene el rol que dice el evento. Si no coincide, se deniega: nunca se
corrige ni se sustituye por el propietario o por otro usuario.
"""
from app.domain.errors import PlanError
from app.repositories import connection, cuotas, identidades


class CuentaNoValida(Exception):
    """La identidad no corresponde a una cuenta activa con ese rol: la petición se deniega sin más detalle."""


def vincular(sujeto, verificado):
    """Alta o acceso de una identidad verificada del proveedor. Devuelve un dict sin datos personales."""
    user_id, estado, propietario, resultado = identidades.admitir(sujeto, verificado)
    return {"user_id": user_id, "estado": estado, "rol": "propietario" if propietario else "usuario",
            "resultado": resultado}


def comprobar(identidad):
    """Lanza CuentaNoValida si la identidad de la petición no es una cuenta activa con su rol."""
    con = connection.conectar()
    try:
        estado, propietario = identidades.estado_de(con)
        # Spec 0106 (T044): una cuenta ordinaria solo con operaciones públicas abiertas y coste acreditado vigente
        abiertas = propietario or cuotas.operaciones_publicas_abiertas(con)
    except PlanError:
        raise CuentaNoValida() from None
    finally:
        con.close()
    if estado != "activo" or propietario != identidad.propietario or not abiertas:
        raise CuentaNoValida()


# ------------------------------------------------------------------ perfil y privacidad (T031 y T049)
AMBITO_LOCAL = "local"
MAXIMO_PREFERENCIAS = 2048
PREFERENCIAS = frozenset({"tema", "pestana_inicial"})


def _vista(datos):
    from app.services.dashboard_service import capacidades
    return {"nombre_visible": datos["nombre_visible"], "preferencias": datos["preferencias"], "estado": datos["estado"],
            "capacidades": capacidades(), "privacidad": datos["privacidad"], "ambito_sesion": AMBITO_LOCAL}


def perfil(repo=None):
    from app.repositories import cuentas
    return _vista((repo or cuentas).leer())


def cambiar_perfil(nombre_visible=None, preferencias=None, quitar_nombre=False, repo=None):
    import json

    from app.domain.errors import ReglaIncumplida
    from app.repositories import cuentas
    if nombre_visible is not None and not nombre_visible.strip():
        raise ReglaIncumplida("El nombre visible no puede estar vacío.")
    if preferencias is not None:
        if set(preferencias) - PREFERENCIAS or len(json.dumps(preferencias, ensure_ascii=False)) > MAXIMO_PREFERENCIAS:
            raise ReglaIncumplida("Esas preferencias no se admiten.")
        if not all(isinstance(v, str) and len(v) <= 32 for v in preferencias.values()):
            raise ReglaIncumplida("Esas preferencias no se admiten.")
    return _vista((repo or cuentas).cambiar_perfil(nombre_visible, preferencias, quitar_nombre))


def privacidad(finalidad, aceptada, version_aviso, repo=None):
    from app.repositories import cuentas
    return _vista((repo or cuentas).registrar_privacidad(finalidad, aceptada, version_aviso))


def exigir_permiso_salud(repo=None):
    """Spec 0106 (T049): una cuenta ordinaria solo guarda datos de salud (peso, báscula, seguimiento) si ha aceptado esa
    finalidad y no la ha retirado. La cuenta propietaria y el PC, como siempre."""
    from app.domain.errors import ReglaIncumplida
    from app.domain.identidad import identidad_peticion
    from app.repositories import cuentas
    identidad = identidad_peticion()
    if identidad is None or identidad.propietario:
        return
    salud = (repo or cuentas).leer()["privacidad"].get("salud")
    if not (salud and salud["aceptada"]):
        raise ReglaIncumplida("Para guardar datos de salud, acepta antes ese uso en «Mi cuenta».")
