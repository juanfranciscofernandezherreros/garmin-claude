"""Migraciones de Amplify con un dueño sin CREATEROLE ni SET ROLE, como amplify_admin (spec 0106). DATOS INVENTADOS.

En Amplify el rol que aplica las migraciones y con el que conectan el panel y el BFF es el dueño de las tablas, no puede
crear roles ni cambiar de rol. Esta prueba monta su propio clúster (los roles son de clúster y en el de las demás
pruebas ya existen), aplica todas las migraciones de `migrations/` con ese rol y comprueba que pasan, que no se crea
ningún rol, que la RLS forzada aísla por usuario cuando la transacción fija `garmin.usuario` y que la conexión del
backend funciona sin `SET ROLE`.
"""
import os
import shutil
import socket
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from backend.tests.integration.pg_efimero import RAIZ, _orden, _programa

MIGRACIONES = sorted((RAIZ / "migrations").glob("*.sql"))
DUENO = "amplify_admin"


class AmplifySinRoles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        initdb, pg_ctl, psql = (_programa(n) for n in ("initdb", "pg_ctl", "psql"))
        if not (initdb and pg_ctl and psql):
            raise unittest.SkipTest("no están los programas de PostgreSQL: sin base de prueba")
        carpeta = Path(tempfile.mkdtemp(prefix="garmin-claude-amplify-"))
        cls.addClassCleanup(shutil.rmtree, carpeta, ignore_errors=True)
        datos = carpeta / "datos"
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            puerto = s.getsockname()[1]
        _orden(initdb, "-D", str(datos), "-U", "postgres", "-A", "trust", "-E", "UTF8", "--locale=C")
        _orden(pg_ctl, "-D", str(datos), "-o", f"-p {puerto} -h 127.0.0.1 -c unix_socket_directories=''",
               "-l", str(carpeta / "registro"), "-w", "start")
        cls.addClassCleanup(_orden, pg_ctl, "-D", str(datos), "-m", "immediate", "-w", "stop")
        raiz = (psql, "-h", "127.0.0.1", "-p", str(puerto), "-U", "postgres", "-v", "ON_ERROR_STOP=1", "-d", "postgres")
        for orden in ("CREATE ROLE anon NOLOGIN", "CREATE ROLE authenticated NOLOGIN",
                      f"CREATE ROLE {DUENO} LOGIN NOSUPERUSER NOCREATEROLE NOBYPASSRLS",
                      f"CREATE DATABASE app OWNER {DUENO}"):
            _orden(*raiz, "-c", orden)
        cls.psql = (psql, "-h", "127.0.0.1", "-p", str(puerto), "-U", DUENO, "-v", "ON_ERROR_STOP=1", "-d", "app",
                    "-X", "-qAt")
        cls.puerto = puerto
        for fichero in MIGRACIONES:  # cada una en su transacción, como el despliegue
            r = subprocess.run([*cls.psql, "-1", "-f", str(fichero)], capture_output=True, text=True, timeout=120)
            if r.returncode:
                raise AssertionError(f"{fichero.name} no se aplica sin CREATEROLE: {r.stderr.strip()}")
        cls._q(None, """
            INSERT INTO garmin.users (username) VALUES ('uno-inventado'), ('dos-inventado');
            INSERT INTO garmin.actividades (user_id, id, inicio, tipo, nombre, datos)
            VALUES (1, 700001, '2026-12-01 08:00', 'running', 'Rodaje inventado', '{}'),
                   (2, 700001, '2026-12-01 09:00', 'running', 'Otro rodaje inventado', '{}'),
                   (2, 700002, '2026-12-02 09:00', 'running', 'Series inventadas', '{}');
            INSERT INTO garmin.notas (user_id, fecha, texto) VALUES (1, '2026-12-01', 'a'), (2, '2026-12-01', 'b');
        """)

    @classmethod
    def _q(cls, _self, sql, fallo=False):
        r = subprocess.run(cls.psql, input=sql, capture_output=True, text=True, timeout=60)
        if fallo:
            assert r.returncode != 0, "se esperaba un error"
            return r.stderr
        assert r.returncode == 0, r.stderr
        return r.stdout.splitlines()

    def q(self, sql, fallo=False):
        return self._q(self, sql, fallo=fallo)

    def como(self, usuario, sql, fallo=False):
        return self.q(f"BEGIN; SELECT set_config('garmin.usuario', '{usuario}', true) \\g /dev/null\n{sql}\nCOMMIT;",
                      fallo=fallo)

    def test_no_crea_roles_y_la_rls_protege_al_dueno(self):
        self.assertEqual(self.q("SELECT count(*) FROM pg_roles WHERE rolname LIKE 'garmin\\_%'"), ["0"])
        self.assertEqual(self.q("SELECT garmin.aislamiento_base()"), ["t"])

    def test_sin_usuario_fijado_el_dueno_lo_ve_todo(self):
        self.assertEqual(self.q("SELECT count(*) FROM garmin.actividades"), ["3"])

    def test_con_usuario_fijado_solo_sus_filas(self):
        self.assertEqual(self.como(1, "SELECT count(*) FROM garmin.actividades;"), ["1"])
        self.assertEqual(self.como(2, "SELECT count(*) FROM garmin.notas;"), ["1"])
        self.assertEqual(self.como(1, "UPDATE garmin.notas SET texto = 'x' WHERE user_id = 2 RETURNING 1;"), [])
        self.assertEqual(self.como(1, "DELETE FROM garmin.actividades WHERE user_id = 2 RETURNING 1;"), [])
        self.assertIn("row-level security", self.como(
            1, "INSERT INTO garmin.notas (user_id, fecha, texto) VALUES (2, '2026-12-03', 'c');", fallo=True))
        self.assertEqual(self.q("SELECT count(*) FROM garmin.notas WHERE user_id = 2"), ["1"])

    def test_un_usuario_no_valido_no_ve_nada(self):
        self.assertEqual(self.como("no-es-un-id", "SELECT count(*) FROM garmin.actividades;"), ["0"])

    def test_el_puente_funciona_como_dueno(self):
        # 20261218080000: registro abierto por defecto (en esta base, con el tope de 3 de 20261217220000)
        self.assertEqual(self.q("SELECT abierta, hueco FROM garmin.estado_admision()"), ["t|t"])
        self.assertEqual(self.q("SELECT limites ->> 'cuentas', limites ->> 'operaciones_publicas' "
                                "FROM garmin.admision_cuenta"), ["3|false"])
        self.q("UPDATE garmin.admision_cuenta SET interruptor = false")
        try:
            self.assertEqual(self.q("SELECT resultado FROM garmin.admitir_identidad('sujeto-inventado', true)"),
                             ["cerrada"])
        finally:
            self.q("UPDATE garmin.admision_cuenta SET interruptor = true")

    def test_con_propietario_la_migracion_del_preview_no_abre(self):
        """La migración del preview sola no abre con ROLE_OWNER dado (la de 20261218080000 abre en todas)."""
        altas = next(f for f in MIGRACIONES if f.name.endswith("_altas_preview.sql"))
        salida = self.q("BEGIN;\nUPDATE garmin.admision_cuenta SET interruptor = false;\n"
                        "INSERT INTO garmin.users_roles (user_id, role_id) "
                        "SELECT 1, id FROM garmin.roles WHERE name = 'ROLE_OWNER';\n"
                        + altas.read_text(encoding="utf-8")
                        + "\nSELECT interruptor FROM garmin.admision_cuenta;\nROLLBACK;")
        self.assertEqual(salida, ["f"])

    def test_el_registro_queda_abierto_por_defecto(self):
        abiertas = next(f for f in MIGRACIONES if f.name.endswith("_altas_abiertas.sql"))
        salida = self.q("BEGIN;\nUPDATE garmin.admision_cuenta SET interruptor = false;\n"
                        "INSERT INTO garmin.users_roles (user_id, role_id) "
                        "SELECT 1, id FROM garmin.roles WHERE name = 'ROLE_OWNER';\n"
                        + abiertas.read_text(encoding="utf-8")
                        + "\nSELECT interruptor FROM garmin.admision_cuenta;\n"
                        "SELECT column_default FROM information_schema.columns WHERE table_schema = 'garmin' "
                        "AND table_name = 'admision_cuenta' AND column_name = 'interruptor';\nROLLBACK;")
        self.assertEqual(salida, ["t", "true"])

    def test_la_conexion_del_backend_no_hace_set_role(self):
        from app.repositories import connection
        connection._ROLES_DISPONIBLES.clear()
        self.addCleanup(connection._ROLES_DISPONIBLES.clear)  # las demás pruebas tienen los roles
        entorno = {"GARMIN_DB_URL": f"postgresql://{DUENO}:sin-clave@127.0.0.1:{self.puerto}/app",
                   "GARMIN_DB_ROL": "garmin_runtime", "GARMIN_USUARIO": "dos-inventado"}
        with mock.patch.dict(os.environ, entorno):
            con = connection.conectar()
            try:
                self.assertEqual(con.run("SELECT count(*) FROM garmin.actividades")[0][0], 2)
                self.assertEqual(con.run("SELECT DISTINCT user_id FROM garmin.notas"), [[2]])
                self.assertEqual(con.run("SELECT current_user")[0][0], DUENO)
            finally:
                con.close()
