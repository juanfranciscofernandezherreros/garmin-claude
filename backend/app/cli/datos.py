"""Los datos de Garmin en la base local, esquema `garmin` (specs 0041 y 0091). El SQL está en app/repositories/garmin_data.py.

Pesajes a mano (mandan sobre los de Garmin del mismo día):
  python backend\\app\\cli\\datos.py pesos                    lista los apuntados a mano
  python backend\\app\\cli\\datos.py peso AAAA-MM-DD KG       apunta o corrige uno
  python backend\\app\\cli\\datos.py quitar-peso AAAA-MM-DD   lo borra
Báscula (composición corporal, spec 0060; el peso se apunta también como pesaje a mano):
  python backend\\app\\cli\\datos.py basculas                              lista las mediciones
  python backend\\app\\cli\\datos.py bascula AAAA-MM-DD campo=valor ...    apunta o corrige una (los campos que no se dan se conservan)
  python backend\\app\\cli\\datos.py quitar-bascula AAAA-MM-DD             la borra (el pesaje a mano se conserva)
  Campos: peso (kg), imc, puntuacion, grasa (%), grasa_perder (kg), agua (%), visceral, osea (kg),
          musculo (kg), proteina (%), basal (kcal), edad. Coma o punto decimal.
  python backend\\app\\cli\\datos.py usuario                  dice de quién son los datos y sus roles
Todo se lee y se escribe solo para el usuario activo (spec 0057, usuario_actual).
La conexión es GARMIN_DB_URL, siempre la base local. Sin conexión no hay datos.
"""
import sys
from datetime import date
from pathlib import Path

if __package__ in (None, ""):  # ejecutado como fichero: backend/ en la ruta
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.services.peso_service import MAXIMO, MINIMO
from app.repositories.garmin_data import BASCULA, BD, ErrorBD, valores_bascula


def main(args):
    if args == ["pesos"]:
        with BD() as bd:
            filas = bd.pesos_manuales()
        for fecha, kg in filas:
            print(fecha, kg)
        print(f"{len(filas)} pesajes a mano")
    elif args == ["basculas"]:
        with BD() as bd:
            filas = bd.basculas()
        for fecha, *resto in filas:
            print(fecha, " ".join(f"{c}={str(v).replace('.', ',')}" for c, v in zip(BASCULA, resto) if v is not None))
        print(f"{len(filas)} mediciones de la báscula")
    elif args[:1] == ["bascula"] and len(args) >= 3:
        try:
            fecha = date.fromisoformat(args[1]).isoformat()
        except ValueError:
            raise ErrorBD("la fecha va como AAAA-MM-DD") from None
        if fecha > date.today().isoformat():
            raise ErrorBD("fecha futura: no se ha guardado")
        valores = valores_bascula(args[2:])
        with BD() as bd:
            bd.poner_bascula(fecha, valores)
        print(f"Guardada la medición del {fecha} ({len(valores)} campos)")
    elif args[:1] == ["quitar-bascula"] and len(args) == 2:
        with BD() as bd:
            borrado = bd.quitar_bascula(args[1])
        print("Borrada" if borrado else "No había ninguna medición ese día")
    elif args == ["usuario"]:
        with BD() as bd:
            filas = bd.run("SELECT u.username, r.name FROM garmin.users u LEFT JOIN garmin.users_roles ur ON ur.user_id = u.id "
                           "LEFT JOIN garmin.roles r ON r.id = ur.role_id WHERE u.id = :u ORDER BY r.name", u=bd.usuario)
        print(filas[0][0], "·", ", ".join(r for _, r in filas if r) or "sin roles")
    elif args[:1] == ["peso"] and len(args) == 3:
        try:
            fecha, kg = date.fromisoformat(args[1]).isoformat(), round(float(args[2].replace(",", ".")), 1)
        except ValueError:
            raise ErrorBD("usa: peso AAAA-MM-DD KG (por ejemplo, peso 2026-01-15 70,5)") from None
        if not MINIMO <= kg <= MAXIMO or fecha > date.today().isoformat():  # los límites de la API
            raise ErrorBD("peso fuera de rango o fecha futura: no se ha guardado")
        with BD() as bd:
            bd.poner_peso(fecha, kg)
        print(f"Guardado el pesaje del {fecha}")
    elif args[:1] == ["quitar-peso"] and len(args) == 2:
        with BD() as bd:
            borrado = bd.quitar_peso(args[1])
        print("Borrado" if borrado else "No había ningún pesaje a mano ese día")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8")
    try:
        sys.exit(main(sys.argv[1:]))
    except ErrorBD as e:
        sys.exit(f"Error: {e}")
