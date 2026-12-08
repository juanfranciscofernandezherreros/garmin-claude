"""Pesajes y báscula del usuario activo para la API (spec 0091). El SQL de escritura es el de garmin_data.BD."""
from app.repositories import garmin_data


def listar():
    """[{fecha, origen, kg}] de Garmin y a mano, del más antiguo al más nuevo."""
    with garmin_data.BD() as bd:
        filas = bd.run("SELECT fecha, origen, kg FROM garmin.pesos WHERE user_id = :u ORDER BY fecha, origen", u=bd.usuario)
    return [{"fecha": f.isoformat(), "origen": o, "kg": float(kg)} for f, o, kg in filas]


def poner(fecha, kg):
    with garmin_data.BD() as bd:
        bd.poner_peso(fecha, kg)


def quitar(fecha):
    with garmin_data.BD() as bd:
        return bd.quitar_peso(fecha)


def listar_bascula():
    with garmin_data.BD() as bd:
        filas = bd.basculas()
    return [{"fecha": f.isoformat(), **{c: None if v is None else float(v) for c, v in zip(garmin_data.BASCULA, resto)}}
            for f, *resto in filas]


def poner_bascula(fecha, valores):
    with garmin_data.BD() as bd:
        bd.poner_bascula(fecha, valores)


def quitar_bascula(fecha):
    with garmin_data.BD() as bd:
        return bd.quitar_bascula(fecha)
