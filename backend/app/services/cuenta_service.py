"""Vínculo de identidad y comprobación de la cuenta de cada petición (spec 0106, T016 y T017).

La identidad de la petición la fija la entrada de Lambda a partir del evento privado del BFF; aquí se comprueba contra
la base que la cuenta existe, está activa y tiene el rol que dice el evento. Si no coincide, se deniega: nunca se
corrige ni se sustituye por el propietario o por otro usuario.
"""
from app.domain.errors import PlanError
from app.repositories import connection, identidades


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
    except PlanError:
        raise CuentaNoValida() from None
    finally:
        con.close()
    if estado != "activo" or propietario != identidad.propietario:
        raise CuentaNoValida()
