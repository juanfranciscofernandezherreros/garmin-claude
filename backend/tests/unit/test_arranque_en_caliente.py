"""P21 (T104-T106): la primera lectura se prepara al arrancar la API, sin cambiar lo que sirve ni bloquear el arranque."""
import asyncio
import logging
import threading
import unittest
from unittest import mock

from app import main
from app.domain.errors import ErrorDashboard
from app.repositories import connection
from app.services import dashboard_service


class Cache:
    def __init__(self, falla=None):
        self.llamadas, self.falla = 0, falla

    def vistas(self):
        self.llamadas += 1
        if self.falla:
            raise self.falla


class CalentarTest(unittest.TestCase):
    def test_prepara_las_vistas_y_con_ellas_el_dashboard(self):
        c = Cache()
        main.calentar(c, logging.getLogger("t"))
        self.assertEqual(c.llamadas, 1)

    def test_un_fallo_no_sale_ni_lleva_datos_al_registro(self):
        log = mock.Mock()
        main.calentar(Cache(ErrorDashboard("postgresql://u:secreto@h/b")), log)
        args = log.info.call_args.args
        self.assertEqual(args[1], "ErrorDashboard")
        self.assertNotIn("secreto", " ".join(map(str, args)))


class CicloTest(unittest.TestCase):
    def tearDown(self):
        connection.cerrar_conjunto()

    def arrancar(self, app):
        async def uno():
            async with app.router.lifespan_context(app):
                pass
        asyncio.run(uno())

    def test_con_la_base_real_se_calienta_en_otro_hilo(self):
        hilos = []
        with mock.patch.object(main.threading, "Thread", side_effect=lambda **k: hilos.append(k) or mock.Mock()):
            self.arrancar(main.crear_app())
        self.assertEqual(len(hilos), 1)
        self.assertIs(hilos[0]["target"], main.calentar)
        self.assertTrue(hilos[0]["daemon"])

    def test_con_un_dashboard_propio_no_se_calienta_ni_se_abren_conexiones(self):
        with mock.patch.object(main.threading, "Thread") as hilo, \
                mock.patch.object(connection, "iniciar_conjunto") as conjunto:
            self.arrancar(main.crear_app(dashboard=lambda: None))
        hilo.assert_not_called()
        conjunto.assert_not_called()

    def test_una_peticion_durante_el_calentamiento_no_construye_dos_veces(self):
        from app.services.dashboard_cache import CacheDashboard
        veces, dentro = [], threading.Event()

        def construir():
            veces.append(1)
            dentro.set()
            threading.Event().wait(0.1)
            return type("D", (), {"capabilities": {}, "model_copy": lambda s, update: s, "data": [], "details": {},
                                  "plan": {}})()
        cache = CacheDashboard(construir, huella=lambda: "h", codigo=lambda: 1)
        with mock.patch("app.services.vistas_service.componer", return_value={}):
            hilo = threading.Thread(target=cache.vistas)
            hilo.start()
            dentro.wait(2)
            cache.dashboard()
            hilo.join(3)
        self.assertEqual(len(veces), 1)


if __name__ == "__main__":
    unittest.main()
