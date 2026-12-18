"""Un PostgreSQL desechable para las pruebas de integración (spec 0089, T030).

Crea un clúster vacío en una carpeta temporal, escucha solo en 127.0.0.1 en un puerto libre y se borra al terminar. No
usa la base del usuario ni lee .env: la cadena y el usuario van en variables de entorno mientras dura la prueba. Sin
los programas de PostgreSQL (PG_BIN, C:\\PostgreSQL\\19\\bin o el PATH) las pruebas se omiten.
"""
import os
import shutil
import socket
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parents[3]
ESQUEMA = RAIZ / "backend" / "db" / "schema.sql"
USUARIO, OTRO = "prueba", "otro"


def _programa(nombre):
    for carpeta in (os.environ.get("PG_BIN"), r"C:\PostgreSQL\19\bin"):
        if carpeta:
            for candidato in (Path(carpeta) / f"{nombre}.exe", Path(carpeta) / nombre):
                if candidato.is_file():
                    return str(candidato)
    return shutil.which(nombre)


def _orden(*args):
    # Sin tuberías: en Windows el servidor las heredaría y la prueba no terminaría
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)


class BaseEfimera(unittest.TestCase):
    """Una base por clase de pruebas, con el esquema del proyecto y dos usuarios."""

    @classmethod
    def setUpClass(cls):
        initdb, pg_ctl, psql = (_programa(n) for n in ("initdb", "pg_ctl", "psql"))
        if not (initdb and pg_ctl and psql):
            raise unittest.SkipTest("no están los programas de PostgreSQL: sin base de prueba")
        carpeta = Path(tempfile.mkdtemp(prefix="garmin-claude-pg-"))
        cls.addClassCleanup(shutil.rmtree, carpeta, ignore_errors=True)
        datos = carpeta / "datos"
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            puerto = s.getsockname()[1]
        _orden(initdb, "-D", str(datos), "-U", "postgres", "-A", "trust", "-E", "UTF8", "--locale=C")
        _orden(pg_ctl, "-D", str(datos), "-o", f"-p {puerto} -h 127.0.0.1 -c unix_socket_directories=''", "-l", str(carpeta / "registro"), "-w", "start")
        cls.addClassCleanup(_orden, pg_ctl, "-D", str(datos), "-m", "immediate", "-w", "stop")
        base = (psql, "-h", "127.0.0.1", "-p", str(puerto), "-U", "postgres", "-v", "ON_ERROR_STOP=1")
        _orden(*base, "-d", "postgres", "-c", "CREATE DATABASE garmin")
        _orden(*base, "-d", "garmin", "-f", str(ESQUEMA))
        cls.psql = (*base, "-d", "garmin")
        cls.psql_base, cls.puerto = base, puerto  # spec 0106: bases adicionales del mismo clúster
        _orden(*base, "-d", "garmin", "-c",
               f"INSERT INTO garmin.users (username) VALUES ('{USUARIO}'), ('{OTRO}')")
        entorno = mock.patch.dict(os.environ, {
            "GARMIN_DB_URL": f"postgresql://postgres:sin-clave@127.0.0.1:{puerto}/garmin", "GARMIN_USUARIO": USUARIO})
        entorno.start()
        cls.addClassCleanup(entorno.stop)

    def sql(self, consulta, **parametros):
        from app.repositories import connection
        con = connection.conectar()
        try:
            return con.run(consulta, **parametros)
        finally:
            con.close()

    def aplicar(self, fichero):
        """Aplica un .sql a la base de prueba, como lo haría quien instala."""
        _orden(*self.psql, "-f", str(fichero))

    def como(self, usuario):
        """Durante el bloque, el usuario activo es otro."""
        return mock.patch.dict(os.environ, {"GARMIN_USUARIO": usuario})
