"""Spec 0096, T195 (P35): la lectura incremental da exactamente lo mismo que leer todo, y nadie modifica lo guardado."""
import json

from app.domain.calculations import datos_garmin as dg
from app.repositories import garmin_data
from backend.tests.integration.pg_efimero import OTRO, BaseEfimera
from backend.tests.integration.test_repositories import actividad


BASE = 960000  # ids propios: la base se comparte con otras pruebas


def foto(bd):
    return json.dumps(bd, sort_keys=True, default=str)


class LecturaIncrementalTest(BaseEfimera):
    def setUp(self):
        super().setUp()
        garmin_data.olvidar_actividades()
        self.addCleanup(self.limpiar)

    def limpiar(self):
        self.sql(f"DELETE FROM garmin.actividades WHERE id >= {BASE} AND id < {BASE + 100}")
        self.sql("DELETE FROM garmin.diario WHERE fecha IN ('2026-11-21', '2026-11-22', '2026-11-23')")
        garmin_data.olvidar_actividades()

    def completa(self):
        garmin_data.olvidar_actividades()
        return garmin_data.leer_todo()

    def test_igual_que_leer_todo_tras_cada_cambio(self):
        with garmin_data.BD() as bd:
            for i in range(1, 6):
                bd.guardar_actividad(actividad(BASE + i, startTimeLocal=f"2026-11-2{i} 10:00:00"), detalle={"splits": {"n": i}, "otro": 1})
            bd.guardar_diario("2026-11-21", "stats", {"totalSteps": 1})
            bd.guardar_diario("2026-11-22", "sleep", {"x": 1})
        garmin_data.leer_todo()  # llena lo guardado
        pasos = [
            lambda b: b.guardar_actividad(actividad(BASE + 3, activityName="Cambiada"), detalle={"splits": {"n": 99}}),
            lambda b: b.guardar_actividad(actividad(BASE + 6, startTimeLocal="2026-11-26 10:00:00")),
            lambda b: b.borrar_actividad(BASE + 1),
            lambda b: b.guardar_diario("2026-11-21", "stats", {"totalSteps": 2}),
            lambda b: b.guardar_diario("2026-11-23", "hrv", {"y": 2}),
        ]
        for paso in pasos:
            with garmin_data.BD() as bd:
                paso(bd)
            incremental = garmin_data.leer_todo()
            self.assertEqual(foto(incremental), foto(self.completa()))
            garmin_data.leer_todo()
        self.assertEqual(sorted(a["activityId"] for a in incremental["actividades"]), [BASE + 2, BASE + 3, BASE + 4, BASE + 5, BASE + 6])
        self.assertEqual(incremental["diario"]["stats"]["2026-11-21"], {"totalSteps": 2})

    def test_sin_cambios_no_vuelve_a_pedir_las_filas(self):
        with garmin_data.BD() as bd:
            bd.guardar_actividad(actividad(BASE + 1))
        primera = garmin_data.leer_todo()
        segunda = garmin_data.leer_todo()
        self.assertIs(primera["actividades"][0], segunda["actividades"][0])  # el mismo objeto: no se ha decodificado otra vez

    def test_los_calculos_no_modifican_lo_guardado(self):
        with garmin_data.BD() as bd:
            for i in range(1, 4):
                bd.guardar_actividad(actividad(BASE + i, startTimeLocal=f"2026-11-2{i} 10:00:00"),
                                     detalle={"splits": {"lapDTOs": [{"distance": 1000.0, "duration": 300.0}]}})
        antes = foto(garmin_data.leer_todo())
        bd = garmin_data.leer_todo()
        filas = dg.filas_actividades(bd["actividades"])
        dg.detalles_actividades(filas, bd["detalles"])
        self.assertEqual(foto(garmin_data.leer_todo()), antes)

    def test_cada_usuario_solo_ve_lo_suyo_con_lo_guardado(self):
        with garmin_data.BD() as bd:
            bd.guardar_actividad(actividad(BASE + 1))
        self.assertEqual(len(garmin_data.leer_todo()["actividades"]), 1)
        with self.como(OTRO):
            self.assertEqual(garmin_data.leer_todo()["actividades"], [])
            with garmin_data.BD() as bd:
                bd.guardar_actividad(actividad(BASE + 2))
            self.assertEqual([a["activityId"] for a in garmin_data.leer_todo()["actividades"]], [BASE + 2])
        self.assertEqual([a["activityId"] for a in garmin_data.leer_todo()["actividades"]], [BASE + 1])
