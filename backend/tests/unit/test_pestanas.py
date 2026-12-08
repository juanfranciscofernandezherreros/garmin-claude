"""Spec 0090: cambiar de pestaña sin recalcular ni reenviar si nada ha cambiado. DATOS INVENTADOS.

El servidor de notas_local.py en un puerto libre, con huella() y construir() falsos: sin base, sin .env y sin Garmin.
"""
import contextlib
import http.client
import io
import json
import threading
import unittest
from unittest import mock

import build_dashboard
import notas_local as nl
from backend.tests.integration.test_snapshots import entradas

D, X, PL = entradas()
DATOS = {"D": D, "X": X, "PL": PL, "leido": "01/01/2026 10:00"}


class PestanasTest(unittest.TestCase):
    def setUp(self):
        self.huella = ("2026-01-05", 1)
        self.lecturas, self.calculos = 0, 0

        def construir():
            self.lecturas += 1
            return dict(DATOS)

        def vistas(datos, real=build_dashboard.vistas_pagina):
            self.calculos += 1
            return real(datos)

        for objeto, nombre, valor in ((nl, "huella", lambda: self.huella), (nl, "construir", construir),
                                      (build_dashboard, "vistas_pagina", vistas)):
            parche = mock.patch.object(objeto, nombre, valor)
            parche.start()
            self.addCleanup(parche.stop)
        limpio = mock.patch.dict(nl._cache, {clave: None for clave in nl._cache})
        limpio.start()
        self.addCleanup(limpio.stop)
        self.servidor = nl.Servidor(("127.0.0.1", 0), nl.Manejador)
        self.puerto = self.servidor.server_address[1]
        threading.Thread(target=self.servidor.serve_forever, daemon=True).start()
        self.addCleanup(self.servidor.server_close)
        self.addCleanup(self.servidor.shutdown)

    def pedir(self, marca=None, consulta="", **cabeceras):
        """(estado, marca, cuerpo en bytes)."""
        envio = {"X-Notas": "1", **({"If-None-Match": marca} if marca else {}), **cabeceras}
        conexion = http.client.HTTPConnection("127.0.0.1", self.puerto, timeout=30)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                conexion.request("GET", "/api/datos" + consulta, headers=envio)
                r = conexion.getresponse()
                return r.status, r.headers.get("ETag"), r.read()
        finally:
            conexion.close()

    def completa(self, respuesta):
        estado, marca, cuerpo = respuesta
        self.assertEqual(estado, 200)
        self.assertEqual(set(json.loads(cuerpo)), {"D", "X", "PL", "leido", "V"})
        self.assertRegex(marca, r'^"[0-9a-f]{16}"$')
        return marca

    def test_sin_cambios_no_se_reenvia_ni_se_calcula(self):
        marca = self.completa(self.pedir())
        for _ in range(3):
            estado, la_misma, cuerpo = self.pedir(marca)
            self.assertEqual((estado, la_misma, cuerpo), (304, marca, b""))
        self.assertEqual((self.lecturas, self.calculos), (1, 1))

    def test_sin_marca_o_con_otra_se_envia_sin_recalcular(self):
        marca = self.completa(self.pedir())
        self.assertEqual(self.completa(self.pedir()), marca)
        self.assertEqual(self.completa(self.pedir('"0000000000000000"')), marca)
        self.assertEqual(self.calculos, 1)

    def test_si_cambian_los_datos_o_el_dia_llega_todo(self):
        marca = self.completa(self.pedir())
        for huella in (("2026-01-05", 2), ("2026-01-06", 2)):
            self.huella = huella
            nueva = self.completa(self.pedir(marca))
            self.assertNotEqual(nueva, marca)
            marca = nueva
        self.assertEqual((self.lecturas, self.calculos), (3, 3))

    def test_recargar_vuelve_a_leer_aunque_traiga_marca(self):
        marca = self.completa(self.pedir())
        self.assertNotEqual(self.completa(self.pedir(marca, "?fresco=1")), marca)
        self.assertEqual((self.lecturas, self.calculos), (2, 2))

    def test_tras_sincronizar_llega_todo(self):
        marca = self.completa(self.pedir())
        nl.sincronizar(lambda script, segundos: (0, "Sync OK (inventado)", ""))
        self.assertNotEqual(self.completa(self.pedir(marca)), marca)

    def test_tras_reiniciar_la_marca_antigua_no_vale(self):
        marca = self.completa(self.pedir())
        nl._cache.update({clave: None for clave in nl._cache})
        self.assertNotEqual(self.completa(self.pedir(marca)), marca)

    def test_las_defensas_no_cambian_con_marca(self):
        marca = self.completa(self.pedir())
        for cabeceras in ({"X-Notas": "0"}, {"Origin": "http://otra.example"}, {"Host": "otra.example"}):
            estado, sin_marca, _ = self.pedir(marca, **cabeceras)
            self.assertEqual((estado, sin_marca), (403, None), cabeceras)


if __name__ == "__main__":
    unittest.main()
