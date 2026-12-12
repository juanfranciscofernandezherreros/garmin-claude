"""T031: la sincronización completa con un Garmin falso y un PostgreSQL desechable.

Ejecuta los mismos programas que el usuario (garmin_sync.main y garmin_details.main). El módulo «garminconnect» se
sustituye entero antes de importarlos: ninguna prueba puede llegar a Garmin.
"""
import contextlib
import importlib
import io
import logging
import os
import sys
import tempfile
import types
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

from app.repositories import garmin_data
from backend.tests.integration.pg_efimero import BaseEfimera

HOY = date.today()


def hace(dias):
    return (HOY - timedelta(days=dias)).isoformat()


def actividad(ident, dias, **cambios):
    return {"activityId": ident, "activityName": f"Inventada {ident}", "startTimeLocal": f"{hace(dias)} 10:00:00",
            "activityType": {"typeKey": "running"}, "distance": 5000.0, "duration": 1500.0, **cambios}


class GarminFalso:
    """Responde a las consultas de lectura. `actividades` y `fallan` los cambia cada prueba."""
    actividades, fallan, llamadas = [], set(), []

    def login(self, ruta):
        self.llamadas.append("login")

    def __getattr__(self, nombre):
        if not nombre.startswith("get_"):
            raise AssertionError(f"la sincronización no debe llamar a {nombre}: solo lee")

        def responder(*args, **kwargs):
            self.llamadas.append(nombre)
            if nombre in self.fallan:
                raise RuntimeError("fallo inventado")
            return self._respuesta(nombre, args)
        return responder

    def _respuesta(self, nombre, args):
        if nombre == "get_activities_by_date":
            return [dict(a) for a in self.actividades if args[0] <= a["startTimeLocal"][:10] <= args[1]]
        if nombre == "get_device_last_used":
            return {"userProfileNumber": 1}
        if nombre in ("get_gear", "get_race_predictions", "get_devices"):
            return []
        return {}


class SyncTest(BaseEfimera):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.tokens = Path(carpeta.name) / "tokens"
        self.tokens.mkdir()
        nada = logging.NullHandler()  # con un manejador puesto, basicConfig no escribe en sync.log
        logging.getLogger().addHandler(nada)
        self.addCleanup(logging.getLogger().removeHandler, nada)
        falso = types.ModuleType("garminconnect")
        falso.Garmin = GarminFalso
        GarminFalso.actividades, GarminFalso.fallan, GarminFalso.llamadas = [], set(), []
        for parche in (mock.patch.dict(sys.modules, {"garminconnect": falso}),
                       mock.patch.dict(os.environ, {"GARMINTOKENS": str(self.tokens)}),
                       mock.patch("time.sleep")):
            parche.start()
            self.addCleanup(parche.stop)
        programas = []
        for nombre in ("app.cli.garmin_sync", "app.cli.garmin_details"):
            sys.modules.pop(nombre, None)  # la ruta de los tokens se decide al importar
            programas.append(importlib.import_module(nombre))
        self.sync, self.detalles = programas
        for tabla in ("actividades", "diario", "metricas", "pesos", "cargas"):
            self.sql(f"DELETE FROM garmin.{tabla}")

    def ejecutar(self, *argumentos, programa=None):
        salida = io.StringIO()
        with mock.patch.object(sys, "argv", ["prueba", *argumentos]), contextlib.redirect_stdout(salida):
            (programa or self.sync).main()
        return salida.getvalue()

    def ids(self):
        with garmin_data.BD() as bd:
            return bd.ids_actividades()

    def nombre(self, ident):
        return self.sql("SELECT nombre FROM garmin.actividades WHERE id = :i", i=ident)[0][0]

    def test_primera_vez_y_repetir_no_duplica(self):
        GarminFalso.actividades = [actividad(1, 20), actividad(2, 1)]
        salida = self.ejecutar("--days", "3")
        self.assertIn("Sync OK (3 días", salida)
        self.assertIn("30 registros diarios", salida)
        self.assertIn("2 actividades nuevas", salida)
        salida = self.ejecutar("--days", "3")
        self.assertIn("0 actividades nuevas, 0 actualizadas, 1 repasadas", salida)  # la reciente se vuelve a bajar
        self.assertEqual(self.ids(), {1, 2})
        self.assertEqual(self.sql("SELECT count(*) FROM garmin.diario")[0][0], 30)

    def test_cambiada(self):
        GarminFalso.actividades = [actividad(1, 20)]
        self.ejecutar("--days", "1")
        GarminFalso.actividades = [actividad(1, 20, activityName="Nueva", distance=6000.0)]
        salida = self.ejecutar("--days", "1")
        self.assertIn("Actividad actualizada: 1 (distancia, nombre)", salida)
        self.assertEqual(self.nombre(1), "Nueva")

    def test_rellena_huecos(self):
        self.ejecutar("--days", "6")
        self.sql("DELETE FROM garmin.diario WHERE tipo = 'sleep' AND fecha = CAST(:f AS DATE)", f=hace(4))
        salida = self.ejecutar("--days", "2")
        self.assertIn("1 huecos rellenados", salida)

    def test_un_fallo_suelto_no_para_el_resto(self):
        GarminFalso.actividades = [actividad(1, 1)]
        GarminFalso.fallan = {"get_sleep_data", "get_activity", "get_user_profile"}
        salida = self.ejecutar("--days", "2")
        self.assertIn("18 registros diarios", salida)
        self.assertIn("1 actividades nuevas", salida)

    def test_si_falla_la_lista_de_actividades_no_se_dice_que_fue_bien(self):
        """Spec 0096, P11: el fallo se ve (salida distinta de 0, sin «Sync OK»), lo demás se guarda y reintentar sirve."""
        GarminFalso.actividades = [actividad(1, 1)]
        GarminFalso.fallan = {"get_activities_by_date"}
        salida = io.StringIO()
        with self.assertRaises(SystemExit) as cierre, contextlib.redirect_stdout(salida):
            with mock.patch.object(sys, "argv", ["prueba", "--days", "2"]):
                self.sync.main()
        self.assertIn("lista de actividades", str(cierre.exception))
        self.assertNotIn("Sync OK", salida.getvalue())
        self.assertIn("Sync INCOMPLETA", salida.getvalue())
        self.assertIn("registros diarios", salida.getvalue())  # lo demás se ha guardado
        self.assertEqual(self.ids(), set())
        GarminFalso.fallan = set()
        self.assertIn("Sync OK", self.ejecutar("--days", "2"))
        self.assertEqual(self.ids(), {1})
        self.assertIn("Sync OK", self.ejecutar("--days", "2"))  # repetir no duplica
        self.assertEqual(self.ids(), {1})

    def test_las_borradas_en_garmin_se_conservan_sin_la_opcion(self):
        GarminFalso.actividades = [actividad(1, 3), actividad(2, 5)]
        self.ejecutar("--days", "1")
        GarminFalso.actividades = [actividad(2, 5)]
        salida = self.ejecutar("--days", "1")
        self.assertIn("Actividad 1 del", salida)
        self.assertIn("se conserva", salida)
        self.assertEqual(self.ids(), {1, 2})
        GarminFalso.actividades = []  # una lista vacía puede ser un fallo: no se borra ni con la opción
        self.ejecutar("--days", "1", "--borrar-eliminadas")
        self.assertEqual(self.ids(), {1, 2})
        GarminFalso.actividades = [actividad(2, 5)]
        self.assertIn("borrada de la base", self.ejecutar("--days", "1", "--borrar-eliminadas"))
        self.assertEqual(self.ids(), {2})

    def test_detalles_solo_pide_lo_que_falta(self):
        GarminFalso.actividades = [actividad(1, 20)]
        self.ejecutar("--days", "1", "--activities-only")
        GarminFalso.fallan = {"get_activity_weather"}
        self.assertIn("Listo: 1 completadas", self.ejecutar(programa=self.detalles))
        GarminFalso.fallan, GarminFalso.llamadas = set(), []
        self.ejecutar(programa=self.detalles)
        self.assertEqual(GarminFalso.llamadas, ["login", "get_activity_weather"])
        GarminFalso.llamadas = []
        self.assertIn("Listo: 0 completadas", self.ejecutar(programa=self.detalles))
        self.assertEqual(GarminFalso.llamadas, [])

    def test_sin_tokens_no_hace_nada(self):
        self.tokens.rmdir()
        with self.assertRaises(SystemExit) as e:
            self.ejecutar()
        self.assertEqual(str(e.exception), "No hay tokens. Ejecuta primero backend\\app\\cli\\garmin_login.py")
        self.assertEqual(GarminFalso.llamadas, [])

    def test_sin_base_no_pide_nada_a_garmin(self):
        with mock.patch.dict(os.environ, {"GARMIN_DB_URL": "postgresql://postgres:secreto@127.0.0.1:1/garmin"}):
            with self.assertRaises(SystemExit) as e:
                self.ejecutar()
        self.assertEqual(str(e.exception), "Error: no se puede conectar con la base local (InterfaceError). "
                                           "No se ha descargado nada.")
        self.assertEqual(GarminFalso.llamadas, [])


if __name__ == "__main__":
    unittest.main()
