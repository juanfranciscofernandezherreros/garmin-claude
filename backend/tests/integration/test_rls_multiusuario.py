"""Ensayo de políticas sobre una tabla de prueba, sin cambiar tablas de producto."""
import subprocess

from backend.tests.integration.pg_efimero import BaseEfimera


class Aislamiento(BaseEfimera):
    def ejecutar(self, sql, fallo=False):
        resultado = subprocess.run([*self.psql, "-X", "-qAt"], input=sql, text=True,
                                   capture_output=True, timeout=30)
        if fallo:
            self.assertNotEqual(resultado.returncode, 0)
            self.assertIn("42501", resultado.stderr)
        else:
            self.assertEqual(resultado.returncode, 0, resultado.stderr)
        return resultado.stdout.splitlines()

    def test_politicas_y_reutilizacion(self):
        self.ejecutar("""
            CREATE ROLE encargado NOLOGIN NOBYPASSRLS;
            CREATE ROLE lector NOLOGIN NOBYPASSRLS;
            CREATE ROLE privilegiado NOLOGIN BYPASSRLS;
            CREATE TABLE public.ensayo (usuario bigint, dato text);
            INSERT INTO ensayo VALUES (1,'P'),(2,'A'),(3,'B');
            ALTER TABLE ensayo OWNER TO encargado;
            GRANT SELECT, INSERT, UPDATE ON ensayo TO lector, privilegiado;
            ALTER TABLE ensayo ENABLE ROW LEVEL SECURITY;
            CREATE POLICY propia ON ensayo
              USING (usuario = nullif(current_setting('prueba.usuario',true),'')::bigint)
              WITH CHECK (usuario = nullif(current_setting('prueba.usuario',true),'')::bigint);
        """)
        self.assertEqual(self.ejecutar("""
            SET ROLE encargado;
            SELECT count(*) FROM ensayo;
            ALTER TABLE ensayo FORCE ROW LEVEL SECURITY;
            SELECT count(*) FROM ensayo;
            RESET ROLE;
            SET ROLE privilegiado;
            SELECT count(*) FROM ensayo;
            RESET ROLE;
            BEGIN;
            SET LOCAL ROLE lector;
            SELECT count(*) FROM ensayo;
            SET LOCAL prueba.usuario = '2';
            SELECT dato FROM ensayo;
            COMMIT;
            SELECT current_user;
            BEGIN;
            SET LOCAL ROLE lector;
            SELECT count(*) FROM ensayo;
            SET LOCAL prueba.usuario = '3';
            SELECT dato FROM ensayo;
            ROLLBACK;
            SELECT current_user;
            BEGIN;
            SET LOCAL ROLE lector;
            SELECT count(*) FROM ensayo;
            ROLLBACK;
        """), ["3", "0", "3", "0", "A", "postgres", "0", "B", "postgres", "0"])
        for sentencia in ("INSERT INTO ensayo VALUES (3,'ajeno')", "UPDATE ensayo SET usuario=3"):
            with self.subTest(sentencia=sentencia):
                self.ejecutar("\\set VERBOSITY verbose\nBEGIN; SET LOCAL ROLE lector; "
                              "SET LOCAL prueba.usuario='2'; " + sentencia + ";", fallo=True)
        self.assertEqual(self.ejecutar("SELECT dato FROM ensayo ORDER BY usuario;"), ["P", "A", "B"])
