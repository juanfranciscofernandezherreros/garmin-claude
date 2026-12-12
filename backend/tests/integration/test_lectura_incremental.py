"""Spec 0096, T195 (P35): la lectura incremental da exactamente lo mismo que leer todo, y nadie modifica lo guardado."""
import json
from unittest import mock

from app.domain.calculations import datos_garmin as dg
from app.repositories import garmin_data
from backend.tests.integration.pg_efimero import ESQUEMA, OTRO, BaseEfimera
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


class ResumenProyectadoTest(BaseEfimera):
    def setUp(self):
        super().setUp()
        garmin_data.olvidar_actividades()
        self.addCleanup(lambda: (self.sql(f"DELETE FROM garmin.actividades WHERE id = {BASE + 50}"),
                                 garmin_data.olvidar_actividades()))

    def test_se_trae_solo_lo_que_el_calculo_lee_y_las_filas_no_cambian(self):
        completo = actividad(BASE + 50, startTimeLocal="2026-11-24 10:00:00", fastestSplit_1000=281.25,
                             ruido={"a": list(range(50))}, **{f"clave{i}": "x" * 40 for i in range(60)})
        with garmin_data.BD() as bd:
            bd.guardar_actividad(completo)
        traida = [a for a in garmin_data.leer_todo()["actividades"] if a["activityId"] == BASE + 50][0]
        self.assertEqual(traida, garmin_data.proyectar_datos(completo))
        self.assertNotIn("ruido", traida)
        self.assertEqual(dg.filas_actividades([traida]), dg.filas_actividades([completo]))


def serie(claves, muestras=40, columnas=12, cambios=None):
    """Una serie como la de Garmin: descriptores con su posición y muestras con todas las columnas."""
    descriptores = [{"key": k, "metricsIndex": i, "unit": {"key": "u"}} for i, k in enumerate(claves)]
    datos = [{"metrics": [None if (m + c) % 7 == 0 else (m * 1.5 + c if c % 2 else m + c) for c in range(columnas)]}
             for m in range(muestras)]
    return {"metricDescriptors": descriptores, "activityDetailMetrics": datos, "activityId": 1, **(cambios or {})}


TODAS = ["directTimestamp", "sumDuration", "directHeartRate", "directSpeed", "directElevation", "directRunCadence",
         "directPower", "sumDistance", "directGrade"]


class SeriesProyectadasTest(BaseEfimera):
    """Spec 0096, P36: el detalle que se trae de la base da exactamente las mismas fichas que el completo."""

    CASOS = {
        "completa": serie(TODAS),
        "sin_potencia_ni_cadencia": serie([k for k in TODAS if k not in ("directPower", "directRunCadence")]),
        "solo_tiempo": serie(["sumDuration"]),
        "ninguna_usada": serie(["directTimestamp", "sumDistance"]),
        "descriptor_repetido": serie(TODAS + ["directHeartRate"], columnas=12),
        "sin_muestras": serie(TODAS, muestras=0),
        "una_muestra": serie(TODAS, muestras=1),
        "muchas_muestras": serie(TODAS, muestras=700),
        "sin_descriptores": {"activityDetailMetrics": serie(TODAS)["activityDetailMetrics"]},
        "descriptores_no_lista": {"metricDescriptors": {"a": 1}, "activityDetailMetrics": serie(TODAS)["activityDetailMetrics"]},
        "sin_muestras_clave": {"metricDescriptors": serie(TODAS)["metricDescriptors"]},
        "indice_no_entero": serie(TODAS, cambios={"metricDescriptors": [{"key": "sumDuration", "metricsIndex": "x"},
                                                                         {"key": "directHeartRate", "metricsIndex": 2}]}),
        "serie_vacia": {},
        "serie_lista": [1, 2],
        "serie_texto": "x",
        "serie_nula": None,
    }

    def setUp(self):
        super().setUp()
        garmin_data.olvidar_actividades()
        self.addCleanup(self.limpiar)

    def limpiar(self):
        self.sql(f"DELETE FROM garmin.actividades WHERE id >= {BASE + 200} AND id < {BASE + 300}")
        garmin_data.olvidar_actividades()

    def test_misma_ficha_con_el_detalle_completo_o_proyectado(self):
        ids = {}
        with garmin_data.BD() as bd:
            for n, (nombre, s) in enumerate(self.CASOS.items()):
                ids[nombre] = BASE + 200 + n
                bd.guardar_actividad(actividad(ids[nombre], startTimeLocal=f"2026-10-{n + 1:02d} 10:00:00"),
                                     detalle={"series": s, "splits": {"lapDTOs": []}, "ruido": {"a": list(range(30))}})
        leido = garmin_data.leer_todo()["detalles"]
        for nombre, s in self.CASOS.items():
            with self.subTest(nombre):
                completo = {"series": s, "splits": {"lapDTOs": []}}
                traido = leido[ids[nombre]]
                self.assertNotIn("ruido", traido)
                self.assertEqual(json.loads(json.dumps(traido["series"])),
                                 json.loads(json.dumps(garmin_data.proyectar_detalle(completo)["series"])))
                try:
                    esperado = dg._detalle_de(completo)
                except (TypeError, IndexError, AttributeError):
                    continue  # el cálculo ya fallaba con ese detalle roto: aquí no tiene que empeorar ni arreglarse
                self.assertEqual(dg._detalle_de(traido), esperado)
        self.assertLess(len(json.dumps(leido[ids["completa"]]["series"])), len(json.dumps(self.CASOS["completa"])) * 0.6)


class DetalleCompactoGuardadoTest(BaseEfimera):
    """Spec 0096, P37: la columna se rellena sola, el esquema se puede reaplicar y sin columna se sigue leyendo."""

    def setUp(self):
        super().setUp()
        garmin_data.olvidar_actividades()
        self.addCleanup(self.limpiar)

    def limpiar(self):
        self.sql(f"DELETE FROM garmin.actividades WHERE id >= {BASE + 300} AND id < {BASE + 400}")
        garmin_data.olvidar_actividades()

    def guardar(self, n, detalle):
        with garmin_data.BD() as bd:
            bd.guardar_actividad(actividad(BASE + 300 + n, startTimeLocal=f"2026-09-{n + 1:02d} 10:00:00"), detalle=detalle)
        return BASE + 300 + n

    def compacto(self, ident):
        return self.sql("SELECT detalle_compacto FROM garmin.actividades WHERE id = :i", i=ident)[0][0]

    def test_se_rellena_al_insertar_y_al_cambiar_el_detalle(self):
        ident = self.guardar(1, {"series": serie(TODAS), "ruido": {"a": [1]}})
        primero = self.compacto(ident)
        self.assertNotIn("ruido", primero)
        self.assertEqual(primero, json.loads(json.dumps(garmin_data.proyectar_detalle({"series": serie(TODAS), "ruido": 1}))))
        with garmin_data.BD() as bd:
            bd.guardar_detalle(ident, {"weather": {"temp": 50}})
        self.assertIn("weather", self.compacto(ident))

    def test_una_actividad_sin_detalle_no_tiene_compacto(self):
        with garmin_data.BD() as bd:
            bd.guardar_actividad(actividad(BASE + 399))
        self.assertIsNone(self.compacto(BASE + 399))

    def test_reaplicar_el_esquema_rellena_lo_anterior_sin_tocar_actualizado(self):
        ident = self.guardar(2, {"series": serie(TODAS)})
        self.sql("UPDATE garmin.actividades SET detalle_compacto = NULL WHERE id = :i", i=ident)
        antes = self.sql("SELECT actualizado FROM garmin.actividades WHERE id = :i", i=ident)[0][0]
        self.aplicar(ESQUEMA)
        self.assertIsNotNone(self.compacto(ident))
        self.assertEqual(self.sql("SELECT actualizado FROM garmin.actividades WHERE id = :i", i=ident)[0][0], antes)
        self.aplicar(ESQUEMA)  # idempotente

    def test_una_fila_sin_rellenar_se_lee_igual(self):
        ident = self.guardar(3, {"series": serie(TODAS), "hr_zones": []})
        igual = garmin_data.leer_todo()["detalles"][ident]
        self.sql("UPDATE garmin.actividades SET detalle_compacto = NULL WHERE id = :i", i=ident)
        garmin_data.olvidar_actividades()
        self.assertEqual(dg._detalle_de(garmin_data.leer_todo()["detalles"][ident]), dg._detalle_de(igual))

    def test_sin_la_columna_se_sigue_leyendo_lo_mismo(self):
        ident = self.guardar(4, {"series": serie(TODAS)})
        con_columna = garmin_data.leer_todo()["detalles"][ident]
        garmin_data.olvidar_actividades()
        with mock.patch.object(garmin_data, "_columna_compacta", return_value=False):
            sin_columna = garmin_data.leer_todo()["detalles"][ident]
        self.assertEqual(dg._detalle_de(sin_columna), dg._detalle_de(con_columna))
        self.assertGreater(len(json.dumps(sin_columna)), len(json.dumps(con_columna)))
