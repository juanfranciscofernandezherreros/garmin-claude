"""P15 y P16 (T073-T076, T080): el detalle que se lee es exactamente el que usan los cálculos; sin base."""
import inspect
import re
import unittest
from unittest import mock

from app.domain.calculations import datos_garmin as dg
from app.domain.errors import NoExiste
from app.repositories import connection, garmin_data

COMPLETO = {
    "splits": {"lapDTOs": [{"distance": 1000.4, "duration": 300.2, "averageHR": 150, "maxHR": 160, "averageSpeed": 3.3333,
                            "elevationGain": 4, "averageRunCadence": 170.4, "averagePower": 250}]},
    "hr_zones": [{"zoneNumber": 2, "secsInZone": 100.4, "zoneLowBoundary": 120}],
    "weather": {"temp": 68, "relativeHumidity": 50, "windSpeed": 3},
    "series": {"metricDescriptors": [{"key": "directHeartRate", "metricsIndex": 0}],
               "activityDetailMetrics": [{"metrics": [150.2]}, {"metrics": [151.6]}]},
    "exercise_sets": {"exerciseSets": [{"setType": "ACTIVE", "exercises": [{"name": "Sentadilla"}],
                                        "repetitionCount": 10, "weight": 20, "duration": 30.2}]},
}
RUIDO = {"polyline": [[1, 2]] * 500, "gps": {"x": list(range(1000))}, "ruido": "z" * 1000}


class ProyeccionTest(unittest.TestCase):
    def test_las_claves_que_lee_el_calculo_estan_todas(self):
        fuente = inspect.getsource(dg._detalle_de)
        leidas = set(re.findall(r'\bd\.get\("(\w+)"\)', fuente))
        self.assertEqual(leidas, set(garmin_data.DETALLE_USADO))

    def test_equivalencia_con_ruido_vacios_y_parciales(self):
        casos = [COMPLETO, {**COMPLETO, **RUIDO}, {}, {"splits": []}, {"splits": None, "hr_zones": None, **RUIDO},
                 {k: COMPLETO[k] for k in ("hr_zones", "weather")}, {"weather": {"temp": None}}, RUIDO]
        for i, caso in enumerate(casos):
            with self.subTest(i):
                self.assertEqual(dg._detalle_de(garmin_data.proyectar_detalle(caso)), dg._detalle_de(caso))

    def test_no_añade_claves_ausentes_ni_cambia_los_tipos_no_objeto(self):
        self.assertEqual(garmin_data.proyectar_detalle({"splits": []}), {"splits": []})
        for raro in (None, [], 3, "x"):
            self.assertEqual(garmin_data.proyectar_detalle(raro), raro)

    def test_la_consulta_lleva_la_misma_lista_de_claves(self):
        sql = garmin_data.PROYECCION_DETALLE
        for k in garmin_data.DETALLE_USADO:
            self.assertIn(f"'{k}'", sql)
        claves = re.search(r"WHERE k IN \(([^)]*)\)", sql).group(1)
        self.assertEqual(re.findall(r"'(\w+)'", claves), list(garmin_data.DETALLE_USADO))

    def test_leer_todo_pide_la_proyeccion_y_conserva_la_foto_unica(self):
        con = mock.Mock()
        # Una actividad por traer: con la lectura incremental (spec 0096, P35) sin filas nuevas no se pide el detalle
        con.run.side_effect = lambda sql, **k: ([[1]] if "users" in sql else [[7, "marca"]] if "actualizado::text FROM garmin.actividades" in sql
                                                else ([[None]] if "max(fecha)" in sql else []))
        garmin_data.olvidar_actividades()
        with mock.patch.object(connection, "conectar", return_value=con), mock.patch.object(connection, "_variable", return_value=""):
            garmin_data.leer_todo()
        garmin_data.olvidar_actividades()
        sqls = [c.args[0] for c in con.run.call_args_list]
        self.assertTrue(sqls[0].startswith("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY"))
        self.assertTrue(any("jsonb_each(detalle)" in q for q in sqls))
        self.assertEqual(sqls[-1], "COMMIT")


class DetalleBajoDemandaTest(unittest.TestCase):
    def leer(self, filas, ident="7"):
        con = mock.Mock()
        con.run.side_effect = lambda sql, **k: [[1]] if "users" in sql else filas
        with mock.patch.object(connection, "conectar", return_value=con), mock.patch.object(connection, "_variable", return_value=""):
            r = garmin_data.leer_detalle_actividad(ident)
        return r, con

    def test_id_valido_con_detalle_completo(self):
        r, con = self.leer([[{**COMPLETO, **RUIDO}]])
        self.assertEqual(r, {**COMPLETO, **RUIDO})
        con.close.assert_called_once()
        sql = [c for c in con.run.call_args_list if "actividades" in c.args[0]][0]
        self.assertIn("user_id = :u", sql.args[0])  # de otro usuario no sale
        self.assertEqual(sql.kwargs["i"], 7)

    def test_existe_sin_detalle(self):
        self.assertIsNone(self.leer([[None]])[0])

    def test_inexistente_u_otro_usuario(self):
        with self.assertRaises(NoExiste):
            self.leer([])

    def test_id_no_numerico_ni_toca_la_base(self):
        for malo in ("abc", "", None, "1; DROP TABLE x"):
            with self.subTest(malo), mock.patch.object(connection, "conectar") as c:
                with self.assertRaises(NoExiste):
                    garmin_data.leer_detalle_actividad(malo)
                c.assert_not_called()

    def test_un_fallo_de_base_se_devuelve_la_conexion_y_no_lleva_datos(self):
        con = mock.Mock()
        con.run.side_effect = lambda sql, **k: [[1]] if "users" in sql else (_ for _ in ()).throw(ConnectionError("pw=secreto"))
        with mock.patch.object(connection, "conectar", return_value=con), mock.patch.object(connection, "_variable", return_value=""):
            with self.assertRaises(garmin_data.ErrorBD) as e:
                garmin_data.leer_detalle_actividad(7)
        self.assertNotIn("secreto", str(e.exception))
        con.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()


class DatosProyectadosTest(unittest.TestCase):
    """Spec 0096, P36: del resumen de cada actividad solo se trae lo que el cálculo lee."""

    RESUMEN = {"activityId": 1, "activityName": "x", "startTimeLocal": "2026-12-01 10:00:00", "distance": 5000.0,
               "duration": 1500.5, "averageSpeed": 3.33, "activityType": {"typeKey": "running", "typeId": 1},
               "fastestSplit_1000": 280.4, "fastestSplit_5000": None, "ruido": {"a": [1, 2, 3]}, "otro": "z",
               "averageHR": 150, "avgStrideLength": 101.23456}

    def test_las_claves_cubren_lo_que_lee_filas_actividades(self):
        fuente = inspect.getsource(dg.filas_actividades)
        leidas = set(re.findall(r'a\.get\(f?"(\w+)', fuente)) | set(re.findall(r'a\["(\w+)"\]', fuente))
        leidas = {"activityType" if k == "activityType" else k for k in leidas}
        self.assertTrue(set(dg.CLAVES) <= set(garmin_data.DATOS_USADOS))
        self.assertIn("activityType", garmin_data.DATOS_USADOS)
        for m in (1000, 1609, 5000):
            self.assertIn(f"fastestSplit_{m}", garmin_data.DATOS_USADOS)
        self.assertTrue(leidas <= set(garmin_data.DATOS_USADOS) | {"fastestSplit_"}, leidas)

    def test_las_filas_son_las_mismas_con_el_resumen_completo_o_proyectado(self):
        completo = [self.RESUMEN, {**self.RESUMEN, "activityId": 2, "startTimeLocal": "2026-12-02 10:00:00"}]
        proyectado = [garmin_data.proyectar_datos(d) for d in completo]
        self.assertEqual(dg.filas_actividades(proyectado), dg.filas_actividades(completo))
        self.assertNotIn("ruido", proyectado[0])

    def test_la_consulta_lleva_la_misma_lista_de_claves(self):
        for k in garmin_data.DATOS_USADOS:
            self.assertIn(f"'{k}'", garmin_data.PROYECCION_DATOS)
        self.assertEqual(garmin_data.PROYECCION_DATOS.count("'"), 2 * len(garmin_data.DATOS_USADOS) + 4)

    def test_lo_que_no_es_un_objeto_se_deja_tal_cual(self):
        for raro in (None, [], 3, "x"):
            self.assertEqual(garmin_data.proyectar_datos(raro), raro)
