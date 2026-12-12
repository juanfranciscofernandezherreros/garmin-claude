"""T017: la caché del dashboard acierta cuando nada cambia y no entrega datos viejos cuando algo cambia.

Contra la API de verdad y la base desechable. Describe cómo se comporta hoy: si algo falla aquí al medir, se anota
como hallazgo y no se corrige en esta spec.
"""
import asyncio
import json
import threading
import unittest
from datetime import date, timedelta

from backend.tests.performance.auditoria import aislamiento, fixtures
from backend.tests.performance.auditoria.api import Asgi
from backend.tests.performance.auditoria.test_aislamiento import HAY_POSTGRES


@unittest.skipUnless(HAY_POSTGRES, "no están los programas de PostgreSQL")
class CacheTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conjunto = fixtures.generar(100)
        cls.instancia = aislamiento.Instancia().__enter__()
        cls.addClassCleanup(cls.instancia.cerrar)
        activa = cls.instancia.activa()
        fixtures.cargar(cls.instancia, cls.conjunto)
        activa.__enter__()
        cls.addClassCleanup(activa.__exit__, None, None, None)

    def setUp(self):
        fixtures.cargar(self.instancia, self.conjunto)
        self.api = Asgi()
        self.addCleanup(self.api.cerrar)

    def sql(self, consulta, **p):
        con = self.instancia.conectar()
        try:
            return con.run(consulta, **p)
        finally:
            con.close()

    def dashboard(self, ruta="/dashboard", **cabeceras):
        estado, cab, cuerpo = self.api("GET", ruta, None, cabeceras)
        return estado, cab.get("etag"), json.loads(cuerpo) if cuerpo else None

    def test_primera_y_repetida_dan_la_misma_marca_y_304(self):
        e1, marca, d1 = self.dashboard()
        e2, otra, d2 = self.dashboard()
        self.assertEqual((e1, e2, marca, d1), (200, 200, otra, d2))
        estado, de_304, cuerpo = self.dashboard(**{"If-None-Match": marca})
        self.assertEqual((estado, de_304, cuerpo), (304, marca, None))

    def test_fresco_reconstruye(self):
        marca = self.dashboard()[1]
        estado, nueva, _ = self.dashboard("/dashboard?fresco=true", **{"If-None-Match": marca})
        self.assertEqual(estado, 200)
        self.assertNotEqual(nueva, marca)

    def test_cambio_de_dia(self):
        marca = self.dashboard()[1]
        self.api.app.state.cache.hoy = lambda: date.today() + timedelta(days=1)
        self.assertNotEqual(self.dashboard()[1], marca)

    def test_insertar_actualizar_y_borrar_se_ven(self):
        _, marca, antes = self.dashboard()
        self.sql("INSERT INTO garmin.actividades (user_id, id, inicio, tipo, datos) "
                 "SELECT user_id, 999999, inicio, tipo, jsonb_set(datos, '{activityId}', '999999') "
                 "FROM garmin.actividades ORDER BY id LIMIT 1")
        _, insertada, despues = self.dashboard(**{"If-None-Match": marca})
        self.assertEqual(len(despues["data"]), len(antes["data"]) + 1)
        self.sql("UPDATE garmin.actividades SET datos = jsonb_set(datos, '{activityName}', '\"Nombre cambiado\"'), "
                 "actualizado = now() WHERE id = 999999")
        _, cambiada, datos = self.dashboard()
        self.assertIn("Nombre cambiado", json.dumps(datos["data"], ensure_ascii=False))
        self.sql("DELETE FROM garmin.actividades WHERE id = 999999")
        _, borrada, datos = self.dashboard()
        self.assertEqual(len(datos["data"]), len(antes["data"]))
        self.assertEqual(len({marca, insertada, cambiada, borrada}), 4)

    def test_las_escrituras_de_la_api_invalidan(self):
        marca = self.dashboard()[1]
        ayer = (date.today() - timedelta(days=1)).isoformat()
        for metodo, ruta, cuerpo in (("PUT", f"/peso/{ayer}", {"kg": 70.2}), ("DELETE", f"/peso/{ayer}", None),
                                     ("PUT", f"/bascula/{ayer}", {"grasa": 15.5}), ("DELETE", f"/bascula/{ayer}", None)):
            with self.subTest(metodo=metodo, ruta=ruta.split("/")[1]):
                self.assertEqual(self.api(metodo, ruta, cuerpo)[0], 200)
                nueva = self.dashboard()[1]
                self.assertNotEqual(nueva, marca)
                marca = nueva

    def test_las_vistas_van_con_el_mismo_dato_y_no_responden_304(self):
        marca = self.dashboard()[1]
        estado, cab, _ = self.api("GET", "/vistas", None, {"If-None-Match": marca})
        self.assertEqual((estado, cab["etag"]), (200, marca))
        self.sql("UPDATE garmin.pesos SET actualizado = clock_timestamp()")
        self.assertNotEqual(self.api("GET", "/vistas")[1]["etag"], marca)

    def test_peticiones_a_la_vez_reciben_la_misma_version(self):
        marcas = []

        def pedir():
            yo = Asgi.__new__(Asgi)  # la misma aplicación, con un bucle propio por hilo
            yo.app, yo.bucle = self.api.app, asyncio.new_event_loop()
            try:
                marcas.append(yo("GET", "/dashboard")[1]["etag"])
            finally:
                yo.bucle.close()

        hilos = [threading.Thread(target=pedir) for _ in range(6)]
        for h in hilos:
            h.start()
        for h in hilos:
            h.join()
        self.assertEqual((len(marcas), len(set(marcas))), (6, 1))

    def test_limite_conocido_un_cambio_que_no_toca_actualizado_no_se_ve(self):
        """La huella mira filas y última modificación. La aplicación siempre pone `actualizado`; un UPDATE a mano
        que no lo haga no invalida. Queda anotado como hallazgo (no es un camino de la aplicación)."""
        marca = self.dashboard()[1]
        self.sql("UPDATE garmin.pesos SET kg = kg + 1 WHERE fecha = (SELECT min(fecha) FROM garmin.pesos)")
        self.assertEqual(self.dashboard()[1], marca)


if __name__ == "__main__":
    unittest.main()
