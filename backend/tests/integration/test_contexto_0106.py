"""Contexto de usuario por transacción con el rol de ejecución real (spec 0106, T014, T015 y T019). DATOS INVENTADOS.

La base desechable lleva el esquema con las políticas de 0106. Con GARMIN_DB_ROL=garmin_runtime cada transacción
asume ese rol (sin BYPASSRLS) y fija el usuario; una consulta sin filtro de usuario solo ve lo suyo. En modo Lambda no
hay usuario por defecto: sin identidad fijada se deniega.
"""
import os
import threading
from unittest import mock

from app.domain.errors import PlanError
from app.domain.identidad import Identidad, fijar, restablecer
from app.repositories import connection, garmin_data, notas
from backend.tests.integration.pg_efimero import OTRO, USUARIO, BaseEfimera


def actividad(i, nombre):
    return {"activityId": i, "activityName": nombre, "activityType": {"typeKey": "running"},
            "startTimeLocal": "2026-12-01 10:00:00", "distance": 5000.0, "duration": 1500.0}


class Contexto0106(BaseEfimera):
    def setUp(self):
        self.ids = {n: self.sql("SELECT id FROM garmin.users WHERE username = :n", n=n)[0][0] for n in (USUARIO, OTRO)}
        rol = mock.patch.dict(os.environ, {"GARMIN_DB_ROL": "garmin_runtime"})
        rol.start()
        self.addCleanup(rol.stop)
        garmin_data.olvidar_actividades()

    def tearDown(self):
        connection.cerrar_conjunto()
        self._sin_rol("DELETE FROM garmin.actividades")
        self._sin_rol("DELETE FROM garmin.notas")

    def _sin_rol(self, consulta, **p):
        with mock.patch.dict(os.environ, {"GARMIN_DB_ROL": ""}):
            return self.sql(consulta, **p)

    def test_consulta_sin_filtro_solo_ve_lo_propio(self):
        with garmin_data.BD() as bd:
            bd.guardar_actividad(actividad(7, "Mía"))
        with self.como(OTRO), garmin_data.BD() as bd:
            bd.guardar_actividad(actividad(7, "Del otro"))
        # Sin predicado de usuario: la política de la base decide
        self.assertEqual(self.sql("SELECT nombre FROM garmin.actividades"), [["Mía"]])
        with self.como(OTRO):
            self.assertEqual(self.sql("SELECT nombre FROM garmin.actividades"), [["Del otro"]])
            self.assertEqual(self.sql("SELECT current_user"), [["garmin_runtime"]])
            self.sql("DELETE FROM garmin.actividades")  # solo borra lo suyo
        self.assertEqual(self._sin_rol("SELECT count(*) FROM garmin.actividades"), [[1]])

    def test_una_transaccion_explicita_lleva_el_contexto_y_no_lo_deja(self):
        con = connection.conectar()
        try:
            con.run("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY")
            self.assertEqual(con.run("SELECT current_user, current_setting('garmin.usuario', true)"),
                             [["garmin_runtime", str(self.ids[USUARIO])]])
            con.run("COMMIT")
            crudo = con._con
            self.assertEqual(crudo.run("SELECT current_user, coalesce(current_setting('garmin.usuario', true), '')"),
                             [["postgres", ""]])
        finally:
            con.close()

    def test_un_error_deshace_y_no_contamina_la_conexion_reutilizada(self):
        connection.iniciar_conjunto(maximo=1)
        con = connection.conectar()
        try:
            with self.assertRaises(Exception):  # fila de otro: la política la rechaza
                con.run("INSERT INTO garmin.notas (user_id, fecha, texto) VALUES (:u, '2026-12-01', 'x')", u=self.ids[OTRO])
        finally:
            con.close()
        with self.como(OTRO):
            notas.crear("2026-12-02", "Nota inventada del otro")
        con = connection.conectar()
        try:
            self.assertEqual(con.run("SELECT texto FROM garmin.notas"), [])  # vuelve a ser USUARIO
        finally:
            con.close()
        self.assertEqual(connection._conjunto.estadisticas["abiertas"], 1)

    def test_en_la_nube_no_hay_usuario_por_defecto(self):
        with mock.patch.dict(os.environ, {"GARMIN_API_MODO": "lambda", "GARMIN_API_ORIGEN": "https://x.amplify.app"}):
            with self.assertRaises(PlanError):
                notas.listar()
            marca = fijar(Identidad(user_id=self.ids[OTRO], rol="usuario"))
            try:
                notas.crear("2026-12-03", "Nota inventada por identidad")
                self.assertEqual([n["texto"] for n in notas.listar()], ["Nota inventada por identidad"])
            finally:
                restablecer(marca)
            with self.assertRaises(PlanError):
                notas.listar()
        self.assertEqual(self._sin_rol("SELECT user_id FROM garmin.notas"), [[self.ids[OTRO]]])

    def test_hilos_simultaneos_no_se_mezclan(self):
        connection.iniciar_conjunto(maximo=2)
        errores, vistas = [], {}

        def trabajar(nombre):
            try:
                marca = fijar(Identidad(user_id=self.ids[nombre], rol="usuario"))
                try:
                    for i in range(15):
                        notas.crear("2026-12-04", f"{nombre}-{i}")
                    vistas[nombre] = {n["texto"].split("-")[0] for n in notas.listar()}
                finally:
                    restablecer(marca)
            except Exception as e:  # pragma: no cover - se informa abajo
                errores.append(e)

        hilos = [threading.Thread(target=trabajar, args=(n,)) for n in (USUARIO, OTRO)]
        for h in hilos:
            h.start()
        for h in hilos:
            h.join(60)
        self.assertEqual(errores, [])
        self.assertEqual(vistas, {USUARIO: {USUARIO}, OTRO: {OTRO}})
