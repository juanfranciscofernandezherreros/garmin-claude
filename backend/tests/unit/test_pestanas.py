"""Specs 0090 y 0091: cambiar de pestaña sin recalcular ni reenviar si nada ha cambiado. DATOS INVENTADOS.

La API de verdad con huella() y construir() falsos: sin base, sin .env y sin Garmin.
"""
import unittest
from datetime import date
from unittest import mock

from app.main import crear_app
from app.services import vistas_service
from app.services.sync_launcher import Sincronizador
from backend.tests.contract.test_dashboard import llamar
from backend.tests.integration.entradas_sinteticas import respuesta_inventada

RESPUESTA = respuesta_inventada()


class PestanasTest(unittest.TestCase):
    def setUp(self):
        self.huella, self.hoy, self.codigo = 1, date(2026, 1, 5), "v1"
        self.lecturas, self.calculos = 0, 0

        def construir():
            self.lecturas += 1
            return RESPUESTA

        def componer(*args, real=vistas_service.componer):
            self.calculos += 1
            return real(*args)

        parche = mock.patch.object(vistas_service, "componer", componer)
        parche.start()
        self.addCleanup(parche.stop)
        self.app = crear_app(dashboard=construir, huella=lambda: self.huella,
                             sincronizar=Sincronizador(lambda script, segundos: (0, "Sync OK (inventado)", "")))
        cache = self.app.state.cache
        cache.hoy, cache.codigo, cache.al_arrancar = lambda: self.hoy, lambda: self.codigo, self.codigo

    def pedir(self, marca=None, consulta="", **cabeceras):
        """(estado, marca, cuerpo) de GET /dashboard."""
        if marca:
            cabeceras["if_none_match"] = marca
        estado, vuelta, cuerpo = llamar(self.app, "GET", "/api/v1/dashboard" + consulta, **cabeceras)
        return estado, vuelta.get("etag"), cuerpo

    def completa(self, respuesta):
        estado, marca, cuerpo = respuesta
        self.assertEqual(estado, 200, cuerpo)
        self.assertIn("data", cuerpo)
        self.assertRegex(marca, r'^"[0-9a-f]{16}"$')
        return marca

    def vistas(self):
        estado, cabeceras, _ = llamar(self.app, "GET", "/api/v1/vistas")
        self.assertEqual(estado, 200)
        return cabeceras.get("etag")

    def test_sin_cambios_no_se_reenvia_ni_se_calcula(self):
        marca = self.completa(self.pedir())
        self.assertEqual(self.vistas(), marca)
        for _ in range(3):
            self.assertEqual(self.pedir(marca), (304, marca, b""))
        self.assertEqual(self.vistas(), marca)
        self.assertEqual((self.lecturas, self.calculos), (1, 1))

    def test_sin_marca_o_con_otra_se_envia_sin_releer(self):
        marca = self.completa(self.pedir())
        self.assertEqual(self.completa(self.pedir()), marca)
        self.assertEqual(self.completa(self.pedir('"0000000000000000"')), marca)
        self.assertEqual(self.lecturas, 1)

    def test_si_cambian_los_datos_o_el_dia_llega_todo(self):
        marca = self.completa(self.pedir())
        for huella, hoy in ((2, date(2026, 1, 5)), (2, date(2026, 1, 6))):
            self.huella, self.hoy = huella, hoy
            nueva = self.completa(self.pedir(marca))
            self.assertNotEqual(nueva, marca)
            marca = nueva
        self.assertEqual(self.lecturas, 3)

    def test_las_vistas_nunca_son_de_una_lectura_vieja(self):
        marca = self.completa(self.pedir())
        self.vistas()
        self.huella = 2  # la página pide dashboard y vistas: las vistas pueden llegar primero
        self.assertNotEqual(self.vistas(), marca)
        self.assertEqual((self.lecturas, self.calculos), (2, 2))

    def test_recargar_vuelve_a_leer_aunque_traiga_marca(self):
        marca = self.completa(self.pedir())
        self.assertNotEqual(self.completa(self.pedir(marca, "?fresco=true")), marca)
        self.assertEqual(self.lecturas, 2)

    def test_tras_sincronizar_llega_todo(self):
        marca = self.completa(self.pedir())
        self.assertEqual(llamar(self.app, "POST", "/api/v1/sync")[0], 200)
        self.assertNotEqual(self.completa(self.pedir(marca)), marca)

    def test_tras_reiniciar_la_marca_antigua_no_vale(self):
        marca = self.completa(self.pedir())
        self.app.state.cache.olvidar()
        self.assertNotEqual(self.completa(self.pedir(marca)), marca)

    def test_si_cambia_el_programa_avisa_de_que_hay_que_reiniciar(self):
        marca = self.completa(self.pedir())
        self.assertNotIn("reiniciar", self.pedir()[2]["capabilities"])
        self.codigo = "v2"
        estado, nueva, cuerpo = self.pedir(marca)
        self.assertEqual((estado, cuerpo["capabilities"]["reiniciar"]), (200, True))
        self.assertNotEqual(nueva, marca)

    def test_las_defensas_no_cambian_con_marca(self):
        marca = self.completa(self.pedir())
        for cabeceras in ({"x_notas": None}, {"origin": "http://otra.example"}, {"host": "otra.example"}):
            estado, sin_marca, _ = self.pedir(marca, **cabeceras)
            self.assertEqual((estado, sin_marca), (403, None), cabeceras)


if __name__ == "__main__":
    unittest.main()
