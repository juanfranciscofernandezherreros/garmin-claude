"""Migración 0106 sobre una base desechable con el esquema anterior (spec 0106, T007 y T019). DATOS INVENTADOS.

Cada prueba crea su propia base en el clúster efímero con el esquema de la nube anterior (migración 20261215170000), le
pone datos sintéticos del propietario y de otra cuenta y aplica la migración entera en una transacción, como manda su
cabecera. Comprueba el vínculo del propietario (inequívoco, ausente o ambiguo), que no se pierde ni cambia nada, las
claves coincidentes entre cuentas, la integridad de las relaciones y la vuelta atrás antes y después de las altas.
"""
import itertools
import re
import subprocess

from backend.tests.integration.pg_efimero import RAIZ, BaseEfimera

ANTERIOR = RAIZ / "migrations" / "20261215170000_garmin.sql"
MIGRACION = RAIZ / "backend" / "db" / "migrations" / "0106_multiusuario.sql"
MIGRACION_NUBE = RAIZ / "migrations" / "20261217120000_multiusuario.sql"
DESHACER = RAIZ / "backend" / "db" / "migrations" / "0106_deshacer.sql"
ESQUEMA = RAIZ / "backend" / "db" / "schema.sql"
SUJETO = "sujeto-propietario_01"
_numero = itertools.count(1)

DATOS = """
INSERT INTO garmin.users (username) VALUES ({propietario}), ('otro-local');
INSERT INTO garmin.users_roles SELECT u.id, r.id FROM garmin.users u CROSS JOIN garmin.roles r WHERE u.id = 1;
INSERT INTO garmin.actividades (user_id, id, inicio, tipo, nombre, datos, detalle)
VALUES (1, 900001, '2026-12-01 08:00', 'running', 'Rodaje inventado', '{{"a": 1}}', '{{"splits": [1]}}'),
       (1, 900002, '2026-12-02 08:00', 'running', 'Series inventadas', '{{"a": 2}}', NULL);
INSERT INTO garmin.diario (user_id, fecha, tipo, datos) VALUES (1, '2026-12-01', 'sueno', '{{"h": 7}}');
INSERT INTO garmin.notas (user_id, fecha, texto) VALUES (1, '2026-12-01', 'Nota inventada');
INSERT INTO garmin.plan (user_id, seccion, clave, datos) VALUES (1, 'textos', 'objetivo', '{{"x": 1}}');
UPDATE garmin.plan SET datos = '{{"x": 2}}' WHERE user_id = 1;
INSERT INTO garmin.importaciones_pdf (id, user_id, expira_en, estado)
VALUES ('00000000-0000-4000-8000-000000000001', 1, now() + interval '1 day', 'lista');
INSERT INTO garmin.sesiones_pdf (id, importacion_id, user_id, posicion, deporte, pagina_origen, fila_calendario,
                                 columna_dia, nombre, pasos, evidencias, avisos, publicable)
VALUES ('00000000-0000-4000-8000-0000000000a1', '00000000-0000-4000-8000-000000000001', 1, 0, 'carrera', 1, 1, 'L',
        'Sesión inventada', '[]', '[]', '[]', true);
"""

# Huella agregada de lo que no tiene que cambiar (recuentos y sumas de comprobación, sin datos)
HUELLA = """
SELECT (SELECT count(*) FROM garmin.users), (SELECT md5(string_agg(id || ':' || username, ',' ORDER BY id)) FROM garmin.users),
       (SELECT md5(string_agg(user_id || ':' || id || ':' || datos::text || coalesce(detalle_compacto::text, '-'), ','
                              ORDER BY user_id, id)) FROM garmin.actividades),
       (SELECT count(*) FROM garmin.diario), (SELECT count(*) FROM garmin.notas), (SELECT count(*) FROM garmin.plan),
       (SELECT count(*) FROM garmin.plan_historial), (SELECT count(*) FROM garmin.sesiones_pdf),
       (SELECT string_agg(r.name, ',' ORDER BY r.name) FROM garmin.users_roles ur JOIN garmin.roles r ON r.id = ur.role_id
         WHERE ur.user_id = 1 AND r.name <> 'ROLE_OWNER');
"""


class Migracion0106(BaseEfimera):
    def setUp(self):
        self.base = f"m0106_{next(_numero)}"
        self._psql("postgres", f"CREATE DATABASE {self.base}")
        self.addCleanup(self._psql, "postgres", f"DROP DATABASE {self.base} WITH (FORCE)")
        self._fichero(ANTERIOR)

    # ------------------------------------------------------------------ utilidades
    def _psql(self, base, sql, *, fallo=False, uno=False):
        r = subprocess.run([*self.psql_base, "-X", "-qAt", *(["-1"] if uno else []), "-d", base], input=sql,
                           text=True, capture_output=True, timeout=60)
        if fallo:
            self.assertNotEqual(r.returncode, 0, "se esperaba un error")
            return r.stderr
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.splitlines()

    def _fichero(self, ruta):
        self._psql(self.base, ruta.read_text(encoding="utf-8"))

    def q(self, sql, **kw):
        return self._psql(self.base, sql, **kw)

    def migrar(self, propietario=None, fallo=False, fichero=MIGRACION):
        previo = f"SELECT set_config('garmin.propietario', '{propietario}', true);\n" if propietario else ""
        return self._psql(self.base, previo + fichero.read_text(encoding="utf-8"), fallo=fallo, uno=True)

    def datos(self, propietario="'propietario-local'"):
        self.q(DATOS.format(propietario=propietario))

    def como(self, usuario, sql, fallo=False):
        """El SQL con el rol de ejecución y el usuario fijados en la transacción, como lo hará la API."""
        return self.q(f"BEGIN; SET LOCAL ROLE garmin_runtime; SELECT set_config('garmin.usuario', '{usuario}', true) \\g /dev/null\n"
                      f"{sql}\nCOMMIT;", fallo=fallo)

    # ------------------------------------------------------------------ vínculo del propietario
    def test_propietario_local_inequivoco(self):
        self.datos()
        antes = self.q(HUELLA)
        self.migrar("propietario-local")
        self.assertEqual(self.q(HUELLA), antes, "la migración no puede cambiar datos, usuarios, roles ni historial")
        self.assertEqual(self.q("SELECT ur.user_id FROM garmin.users_roles ur JOIN garmin.roles r ON r.id = ur.role_id "
                                "WHERE r.name = 'ROLE_OWNER'"), ["1"])
        self.assertEqual(self.q("SELECT count(*) FROM garmin.identidades"), ["0"], "en local no hay identidad de Amplify")
        self.assertEqual(self.q("SELECT interruptor FROM garmin.admision_cuenta"), ["f"], "altas apagadas por defecto")
        for tabla in ("perfil_cuenta", "privacidad_cuenta", "plan_borradores", "supresiones", "cuotas_uso"):
            self.assertEqual(self.q(f"SELECT count(*) FROM garmin.{tabla}"), ["0"], f"{tabla} nace vacía")

    def test_propietario_de_la_nube_por_su_vinculo_historico(self):
        self.datos(f"'auth:{SUJETO}'")
        antes = self.q(HUELLA)
        self.migrar(fichero=MIGRACION_NUBE)  # sin garmin.propietario: el vínculo histórico id=1
        self.assertEqual(self.q(HUELLA), antes)
        self.assertEqual(self.q("SELECT user_id, auth_subject, estado FROM garmin.identidades"), [f"1|{SUJETO}|activo"])

    def test_rama_nueva_de_amplify_sin_propietario_no_abre_altas(self):
        self.migrar(fichero=MIGRACION_NUBE)
        self.assertEqual(self.q("SELECT count(*) FROM garmin.users"), ["0"])
        self.assertEqual(self.q("SELECT count(*) FROM garmin.identidades"), ["0"])
        self.assertEqual(self.q("SELECT count(*) FROM garmin.users_roles"), ["0"])
        self.assertEqual(self.q("SELECT interruptor FROM garmin.admision_cuenta"), ["f"])
        self.assertEqual(self.q("SELECT garmin.propietario_mcp() IS NULL"), ["t"])
        self.assertEqual(self.q("SELECT resultado FROM garmin.admitir_identidad('preview-sintetico', true)"),
                         ["cerrada"])

    def test_nube_con_usuarios_sin_vinculo_no_migra(self):
        self.datos()
        antes = self.q(HUELLA)
        self.assertIn("0106", self.migrar(fichero=MIGRACION_NUBE, fallo=True))
        self.assertEqual(self.q(HUELLA), antes)
        self.assertEqual(self.q("SELECT to_regclass('garmin.identidades') IS NULL"), ["t"])

    def test_vinculo_ausente_o_ambiguo_no_cambia_nada(self):
        casos = {
            "sin vínculo auth: ni propietario": ("'propietario-local'", None, None),
            "propietario inexistente": ("'propietario-local'", "nadie", None),
            "dos vínculos auth:": (f"'auth:{SUJETO}'", None, "UPDATE garmin.users SET username = 'auth:otro' WHERE id = 2"),
            "auth: que no es el id 1": ("'propietario-local'", None,
                                        "UPDATE garmin.users SET username = 'auth:otro' WHERE id = 2"),
            "propietario con otra auth: ajena": (f"'auth:{SUJETO}'", f"auth:{SUJETO}",
                                                 "UPDATE garmin.users SET username = 'auth:otro' WHERE id = 2"),
            "auth: no válido": ("'auth:mal sujeto'", "auth:mal sujeto", None),
        }
        for nombre, (propietario, ajuste, previo) in casos.items():
            with self.subTest(nombre):
                self.q("DROP SCHEMA garmin CASCADE")
                self._fichero(ANTERIOR)
                self.datos(propietario)
                if previo:
                    self.q(previo)
                antes = self.q(HUELLA)
                error = self.migrar(ajuste, fallo=True)
                self.assertIn("0106", error)
                self.assertEqual(self.q(HUELLA), antes)
                self.assertEqual(self.q("SELECT to_regclass('garmin.identidades') IS NULL"), ["t"])

    def test_no_se_aplica_dos_veces(self):
        self.datos()
        self.migrar("propietario-local")
        self.assertIn("ya está aplicada", self.migrar("propietario-local", fallo=True))

    # ------------------------------------------------------------------ invariantes tras migrar
    def test_alta_duplicada_y_segundo_propietario_rechazados(self):
        self.datos(f"'auth:{SUJETO}'")
        self.migrar()
        self.assertIn("auth_subject", self.q(f"INSERT INTO garmin.identidades (user_id, auth_subject) VALUES (2, '{SUJETO}')",
                                             fallo=True))
        self.assertIn("ya hay una cuenta propietaria",
                      self.q("INSERT INTO garmin.users_roles SELECT 2, id FROM garmin.roles WHERE name = 'ROLE_OWNER'",
                             fallo=True))

    def test_mismo_id_de_garmin_en_dos_cuentas_y_usuario_inmutable(self):
        self.datos()
        self.migrar("propietario-local")
        self.q("INSERT INTO garmin.actividades (user_id, id, nombre, datos) VALUES (2, 900001, 'Ajena inventada', '{}')")
        self.assertEqual(self.q("SELECT user_id, nombre FROM garmin.actividades WHERE id = 900001 ORDER BY user_id"),
                         ["1|Rodaje inventado", "2|Ajena inventada"])
        for tabla, filtro in (("actividades", "id = 900002"), ("notas", "true"), ("plan", "true")):
            with self.subTest(tabla):
                self.assertIn("42501", self.q(f"\\set VERBOSITY verbose\nUPDATE garmin.{tabla} SET user_id = 2 WHERE {filtro}",
                                              fallo=True))

    def test_integridad_de_relaciones(self):
        self.datos()
        self.migrar("propietario-local")
        self.assertEqual(self.q("SELECT count(*) FROM pg_constraint WHERE connamespace = 'garmin'::regnamespace "
                                "AND contype = 'f' AND NOT convalidated"), ["0"])
        self.assertEqual(self.q("SELECT count(*) FROM garmin.sesiones_pdf s JOIN garmin.importaciones_pdf i "
                                "ON (i.id, i.user_id) = (s.importacion_id, s.user_id)"), ["1"])
        # Una publicación no puede salir de la sesión importada de otro usuario
        self.assertIn("no es de este usuario", self.q(
            "INSERT INTO garmin.publicaciones_pdf (idempotency_key, user_id, sesion_id, estado) VALUES "
            "('00000000-0000-4000-8000-0000000000b1', 2, '00000000-0000-4000-8000-0000000000a1', 'en_progreso')",
            fallo=True))
        self.q("INSERT INTO garmin.publicaciones_pdf (idempotency_key, user_id, sesion_id, estado) VALUES "
               "('00000000-0000-4000-8000-0000000000b1', 1, '00000000-0000-4000-8000-0000000000a1', 'en_progreso')")

    def test_politicas_con_el_rol_de_ejecucion_sin_filtro(self):
        self.datos()
        self.migrar("propietario-local")
        self.q("INSERT INTO garmin.actividades (user_id, id, nombre, datos) VALUES (2, 900001, 'Ajena inventada', '{}');"
               "INSERT INTO garmin.notas (user_id, fecha, texto) VALUES (2, '2026-12-01', 'Ajena')")
        self.assertEqual(self.como(1, "SELECT nombre FROM garmin.actividades ORDER BY id;"),
                         ["Rodaje inventado", "Series inventadas"])
        self.assertEqual(self.como(2, "SELECT nombre FROM garmin.actividades;"), ["Ajena inventada"])
        self.assertEqual(self.q("BEGIN; SET LOCAL ROLE garmin_runtime; SELECT count(*) FROM garmin.actividades; "
                                "SELECT count(*) FROM garmin.users; COMMIT;"), ["0", "0"], "sin usuario no ve nada")
        self.assertEqual(self.como(2, "UPDATE garmin.notas SET texto = 'x' WHERE user_id = 1;"
                                      "DELETE FROM garmin.actividades WHERE user_id = 1;"), [])
        self.assertEqual(self.q("SELECT count(*) FROM garmin.actividades WHERE user_id = 1"), ["2"])
        self.assertIn("row-level security", self.como(
            2, "INSERT INTO garmin.notas (user_id, fecha, texto) VALUES (1, '2026-12-02', 'intrusa');", fallo=True))
        for tabla in ("admision_cuenta", "cuotas_uso", "supresiones"):
            with self.subTest(tabla):
                self.assertIn("permission denied", self.como(2, f"SELECT * FROM garmin.{tabla};", fallo=True))
        self.assertEqual(self.q("SELECT rolbypassrls, rolcanlogin, rolsuper FROM pg_roles WHERE rolname = 'garmin_runtime'"),
                         ["f|f|f"])
        self.assertEqual(self.q("SELECT count(*) FROM pg_class c WHERE c.relnamespace = 'garmin'::regnamespace "
                                "AND c.relkind = 'r' AND NOT c.relrowsecurity"), ["0"], "todas las tablas con RLS")
        self.assertIn("must be owner", self.como(1, "ALTER TABLE garmin.notas DISABLE ROW LEVEL SECURITY;", fallo=True))
        self.assertIn("permission denied", self.como(1, "TRUNCATE garmin.notas;", fallo=True))

    def test_historial_del_plan_no_se_regenera_al_borrar_la_cuenta(self):
        self.datos(f"'auth:{SUJETO}'")
        self.migrar()
        antes = self.q("SELECT count(*) FROM garmin.plan_historial")
        self.q("UPDATE garmin.identidades SET estado = 'borrando' WHERE user_id = 1; DELETE FROM garmin.plan WHERE user_id = 1")
        self.assertEqual(self.q("SELECT count(*) FROM garmin.plan_historial"), antes)

    # ------------------------------------------------------------------ esquema de instalaciones nuevas
    def test_el_esquema_tiene_el_mismo_bloque_que_las_migraciones(self):
        patron = re.compile(r"-- >>> 0106 común.*?-- <<< 0106 común", re.S)
        bloques = {f.name: patron.search(f.read_text(encoding="utf-8")).group(0)
                   for f in (ESQUEMA, MIGRACION, MIGRACION_NUBE)}
        self.assertEqual(len(set(bloques.values())), 1, "el bloque común de 0106 no coincide")

    def test_el_esquema_rechaza_una_base_anterior_sin_migrar(self):
        self.datos()
        self.assertIn("aplica antes backend/db/migrations/0106_multiusuario.sql",
                      self._psql(self.base, ESQUEMA.read_text(encoding="utf-8"), fallo=True))

    def test_esquema_nuevo_y_migrado_coinciden(self):
        self.datos()
        self.migrar("propietario-local")
        nueva = f"{self.base}_nueva"
        self._psql("postgres", f"CREATE DATABASE {nueva}")
        self.addCleanup(self._psql, "postgres", f"DROP DATABASE {nueva} WITH (FORCE)")
        self._psql(nueva, ESQUEMA.read_text(encoding="utf-8"))
        self._psql(nueva, ESQUEMA.read_text(encoding="utf-8"))  # idempotente
        forma = ("SELECT string_agg(format('%s.%s %s %s', table_name, column_name, data_type, is_nullable), ';' "
                 "ORDER BY table_name, column_name) FROM information_schema.columns WHERE table_schema = 'garmin';"
                 "SELECT string_agg(format('%s %s', conrelid::regclass, pg_get_constraintdef(oid)), ';' "
                 "ORDER BY conrelid::regclass::text, pg_get_constraintdef(oid)) "
                 "FROM pg_constraint WHERE connamespace = 'garmin'::regnamespace;"
                 "SELECT string_agg(format('%s.%s', tablename, policyname), ';' ORDER BY tablename, policyname) FROM pg_policies "
                 "WHERE schemaname = 'garmin';")
        self.assertEqual(self._psql(nueva, forma), self.q(forma))

    # ------------------------------------------------------------------ vuelta atrás
    def test_deshacer_antes_de_las_altas_devuelve_el_esquema_anterior(self):
        self.datos(f"'auth:{SUJETO}'")
        antes = self.q(HUELLA)
        self.migrar()
        self.q(DESHACER.read_text(encoding="utf-8"), uno=True)
        self.assertEqual(self.q(HUELLA), antes)
        self.assertEqual(self.q("SELECT to_regclass('garmin.identidades') IS NULL, "
                                "(SELECT count(*) FROM garmin.roles WHERE name = 'ROLE_OWNER'), "
                                "(SELECT count(*) FROM pg_policies WHERE schemaname = 'garmin')"), ["t|0|0"])
        self.migrar()  # y se puede volver a aplicar

    def test_deshacer_tras_altas_o_con_colisiones_se_niega_sin_cambiar_nada(self):
        for nombre, alta in (("alta", "INSERT INTO garmin.identidades (user_id, auth_subject) VALUES (2, 'otra')"),
                             ("colisión", "INSERT INTO garmin.actividades (user_id, id, datos) VALUES (2, 900001, '{}')"),
                             ("perfil", "INSERT INTO garmin.perfil_cuenta (user_id) VALUES (2)")):
            with self.subTest(nombre):
                self.q("DROP SCHEMA garmin CASCADE")
                self._fichero(ANTERIOR)
                self.datos(f"'auth:{SUJETO}'")
                self.migrar()
                self.q(alta)
                antes = self.q(HUELLA + "SELECT count(*) FROM garmin.identidades;")
                self.assertIn("no se deshace", self.q(DESHACER.read_text(encoding="utf-8"), fallo=True, uno=True))
                self.assertEqual(self.q(HUELLA + "SELECT count(*) FROM garmin.identidades;"), antes)
