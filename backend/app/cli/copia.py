"""Copia de seguridad y restauración de la base local (spec 0096, P6-B).

  copia.py crear CARPETA            guarda el esquema «garmin» en CARPETA/garmin-AAAAMMDD-HHMMSS.dump y lo verifica
  copia.py verificar FICHERO        comprueba que la copia se puede leer y trae las tablas del esquema
  copia.py restaurar FICHERO BASE   restaura en BASE, una base local vacía y distinta de la activa (créala antes)

Solo en loopback. La contraseña viaja por el entorno del programa, nunca por la línea de órdenes ni por la pantalla.
La copia lleva datos de salud: se rechaza una carpeta dentro del proyecto (no debe acabar en git) y nunca se envía a
ningún servicio. No toca Garmin Connect ni borra nada de la base activa."""
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

if __package__ in (None, ""):  # ejecutado como fichero: backend/ en la ruta
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.domain.errors import PlanError
from app.repositories import connection

TABLAS_ESPERADAS = ("users", "actividades", "diario", "plan")


def _programa(nombre):
    for carpeta in (os.environ.get("PG_BIN"), r"C:\PostgreSQL\19\bin"):
        if carpeta:
            for candidato in (Path(carpeta) / f"{nombre}.exe", Path(carpeta) / nombre):
                if candidato.is_file():
                    return str(candidato)
    encontrado = shutil.which(nombre)
    if not encontrado:
        raise PlanError(f"no se encuentra {nombre}: instala las herramientas de PostgreSQL o indica PG_BIN")
    return encontrado


def _conexion(url=None):
    url = url or connection.url_base()
    if not url:
        raise PlanError(f"falta {connection.VARIABLE} en .env")
    return connection.parametros_conexion(url)


def _ejecutar(programa, argumentos, datos, base=None, limite=3600):
    entorno = {**os.environ, "PGPASSWORD": datos["password"]}
    orden = [_programa(programa), "-h", datos["host"], "-p", str(datos["port"]), "-U", datos["user"], *argumentos]
    if base:
        orden += ["-d", base]
    r = subprocess.run(orden, env=entorno, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=limite)
    return r.returncode, r.stdout


def _fuera_del_proyecto(carpeta):
    destino = Path(carpeta).resolve()
    if destino == connection.ROOT or connection.ROOT in destino.parents:
        raise PlanError("la copia lleva datos de salud: guárdala fuera de la carpeta del proyecto")
    return destino


def verificar(fichero):
    """Lee el índice de la copia: existe, no está vacía y trae las tablas del esquema garmin."""
    ruta = Path(fichero)
    if not ruta.is_file() or ruta.stat().st_size == 0:
        raise PlanError("la copia no existe o está vacía")
    r = subprocess.run([_programa("pg_restore"), "--list", str(ruta)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=300)
    if r.returncode:
        raise PlanError("la copia no se puede leer: está dañada o no es de este programa")
    faltan = [t for t in TABLAS_ESPERADAS if f" TABLE garmin {t} " not in r.stdout]
    if faltan:
        raise PlanError(f"la copia no trae las tablas: {', '.join(faltan)}")
    return ruta.stat().st_size


def crear(carpeta, url=None, ahora=None):
    datos = _conexion(url)
    destino = _fuera_del_proyecto(carpeta)
    destino.mkdir(parents=True, exist_ok=True)
    fichero = destino / f"garmin-{(ahora or datetime.now()).strftime('%Y%m%d-%H%M%S')}.dump"
    if fichero.exists():
        raise PlanError("ya hay una copia con ese nombre: espera un segundo y repite")
    codigo, _ = _ejecutar("pg_dump", ["-Fc", "-n", "garmin", "--no-owner", "-f", str(fichero)], datos, datos["database"])
    if codigo:
        fichero.unlink(missing_ok=True)
        raise PlanError("no se ha podido crear la copia (¿está la base en marcha?)")
    try:
        verificar(fichero)
    except PlanError:
        fichero.unlink(missing_ok=True)
        raise
    return fichero


def restaurar(fichero, base, url=None):
    """Restaura en una base local vacía y distinta de la activa; la activa no se toca."""
    datos = _conexion(url)
    if base == datos["database"]:
        raise PlanError("no se restaura sobre la base activa: crea una base vacía y pásala como destino")
    verificar(fichero)
    codigo, salida = _ejecutar("psql", ["-At", "-c", "SELECT count(*) FROM pg_tables WHERE schemaname = 'garmin'"],
                               datos, base)
    if codigo:
        raise PlanError("no se puede abrir la base de destino: créala antes")
    if salida.strip() != "0":
        raise PlanError("la base de destino no está vacía: no se restaura encima de datos")
    codigo, _ = _ejecutar("pg_restore", ["--no-owner", "--exit-on-error", str(fichero)], datos, base)
    if codigo:
        raise PlanError("la restauración ha fallado: la base de destino queda a medias, bórrala y vuelve a crearla")
    codigo, salida = _ejecutar("psql", ["-At", "-c", "SELECT count(*) FROM garmin.users"], datos, base)
    if codigo:
        raise PlanError("la base restaurada no responde a la comprobación posterior")
    return int(salida.strip() or 0)


def main(args):
    try:
        if args[:1] == ["crear"] and len(args) == 2:
            print(f"Copia creada y verificada: {crear(args[1])}")
        elif args[:1] == ["verificar"] and len(args) == 2:
            print(f"Copia correcta ({verificar(args[1])} bytes)")
        elif args[:1] == ["restaurar"] and len(args) == 3:
            print(f"Restaurada en «{args[2]}» ({restaurar(args[1], args[2])} usuarios)")
        else:
            print(__doc__)
            return 2
    except (PlanError, subprocess.TimeoutExpired) as e:
        print(f"Error: {e}" if isinstance(e, PlanError) else "Error: la operación ha tardado demasiado")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
