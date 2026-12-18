"""Puente de identidad sobre la base desechable (spec 0106, T016 y T019). DATOS INVENTADOS, sin proveedor real."""
import threading

from app.repositories import identidades
from backend.tests.integration.pg_efimero import BaseEfimera


class Identidades0106(BaseEfimera):
    def setUp(self):
        self.sql("DELETE FROM garmin.perfil_cuenta; DELETE FROM garmin.identidades; DELETE FROM garmin.supresiones")
        self.sql("DELETE FROM garmin.users_roles WHERE user_id IN (SELECT id FROM garmin.users WHERE username LIKE 'auth:%')")
        self.sql("DELETE FROM garmin.users WHERE username LIKE 'auth:%'")
        self.sql("UPDATE garmin.admision_cuenta SET interruptor = false, limites = '{\"cuentas\": 2}'")

    def abrir(self, cupo=2):
        self.sql("UPDATE garmin.admision_cuenta SET interruptor = true, limites = CAST(:l AS JSONB)", l=f'{{"cuentas": {cupo}}}')

    def test_cerrada_por_defecto_y_sin_verificar_no_crea_nada(self):
        self.assertEqual(identidades.admitir("sujeto-A", True)[3], "cerrada")
        self.abrir()
        self.assertEqual(identidades.admitir("sujeto-A", False), (None, None, False, "no_verificada"))
        self.assertEqual(self.sql("SELECT count(*) FROM garmin.identidades"), [[0]])

    def test_alta_una_sola_vez_sin_privilegios_ni_datos(self):
        self.abrir()
        uid, estado, propietario, resultado = identidades.admitir("sujeto-A", True)
        self.assertEqual((estado, propietario, resultado), ("activo", False, "creada"))
        self.assertEqual(identidades.admitir("sujeto-A", True), (uid, "activo", False, "existente"))
        self.assertEqual(self.sql("SELECT r.name FROM garmin.users_roles ur JOIN garmin.roles r ON r.id = ur.role_id "
                                  "WHERE ur.user_id = :u", u=uid), [["ROLE_USER"]])
        for tabla in ("actividades", "plan", "notas", "pesos", "plan_borradores"):
            self.assertEqual(self.sql(f"SELECT count(*) FROM garmin.{tabla} WHERE user_id = :u", u=uid), [[0]], tabla)

    def test_cupo_y_altas_simultaneas(self):
        self.abrir(cupo=2)
        resultados = []
        hilos = [threading.Thread(target=lambda n=n: resultados.append(identidades.admitir(f"sujeto-{n % 3}", True)[3]))
                 for n in range(9)]
        for h in hilos:
            h.start()
        for h in hilos:
            h.join(60)
        self.assertEqual(self.sql("SELECT count(*) FROM garmin.identidades"), [[2]])
        self.assertEqual(resultados.count("creada"), 2)
        self.assertIn("cupo", resultados)

    def test_una_cuenta_ya_admitida_entra_con_el_registro_cerrado_y_una_suprimida_no_vuelve(self):
        self.abrir()
        uid = identidades.admitir("sujeto-B", True)[0]
        self.sql("UPDATE garmin.admision_cuenta SET interruptor = false")
        self.assertEqual(identidades.admitir("sujeto-B", True)[3], "existente")
        self.sql("UPDATE garmin.identidades SET estado = 'suspendido' WHERE user_id = :u", u=uid)
        self.assertEqual(identidades.admitir("sujeto-B", True)[1], "suspendido")
        self.abrir()
        self.sql("INSERT INTO garmin.supresiones (id_opaco, estado) SELECT garmin.id_opaco('sujeto-C'), 'completada'")
        self.assertEqual(identidades.admitir("sujeto-C", True)[3], "suprimida")

    def test_el_puente_no_ve_ninguna_tabla(self):
        con = self.conexion_cruda()
        try:
            con.run("BEGIN")
            con.run("SET LOCAL ROLE garmin_puente")
            for tabla in ("users", "identidades", "actividades", "admision_cuenta"):
                with self.subTest(tabla):
                    con.run("SAVEPOINT s")
                    with self.assertRaises(Exception):
                        con.run(f"SELECT 1 FROM garmin.{tabla} LIMIT 1")
                    con.run("ROLLBACK TO SAVEPOINT s")
            con.run("ROLLBACK")
        finally:
            con.close()

    def conexion_cruda(self):
        from app.repositories import connection
        return connection._abrir()

    def test_estado_de_admision_sin_datos_de_cuentas(self):
        con = self.conexion_cruda()
        try:
            con.run("BEGIN")
            con.run("SET LOCAL ROLE garmin_puente")
            self.assertEqual(con.run("SELECT abierta, hueco FROM garmin.estado_admision()"), [[False, True]])
            con.run("ROLLBACK")
        finally:
            con.close()
        self.abrir(cupo=1)
        identidades.admitir("sujeto-D", True)
        con = self.conexion_cruda()
        try:
            self.assertEqual(con.run("SELECT abierta, hueco FROM garmin.estado_admision()"), [[True, False]])
        finally:
            con.close()
