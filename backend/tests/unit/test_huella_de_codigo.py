"""P13 (T064-T066): el escaneo del código no se repite en cada petición."""
import threading
import unittest
from datetime import date

from app.services.dashboard_cache import CacheDashboard, HuellaDeCodigo


class Escaner:
    def __init__(self):
        self.version, self.llamadas = 1, 0

    def __call__(self):
        self.llamadas += 1
        return self.version


class HuellaDeCodigoTest(unittest.TestCase):
    def setUp(self):
        self.e, self.t = Escaner(), [0.0]
        self.h = HuellaDeCodigo(self.e, intervalo=2, reloj=lambda: self.t[0])

    def test_hit_repetido_no_escanea(self):
        for _ in range(50):
            self.h()
        self.assertEqual((self.h.escaneos, self.e.llamadas), (1, 1))

    def test_un_cambio_se_nota_pasado_el_intervalo(self):
        self.h()
        self.e.version = 2  # alta, cambio o baja de un fichero
        self.t[0] = 1.9
        self.assertEqual(self.h(), 1)
        self.t[0] = 2.0
        self.assertEqual(self.h(), 2)
        self.assertEqual(self.h.escaneos, 2)

    def test_olvidar_fuerza_el_escaneo(self):
        self.h()
        self.e.version = 3
        self.h.olvidar()
        self.assertEqual(self.h(), 3)

    def test_concurrencia_un_solo_escaneo(self):
        hilos = [threading.Thread(target=self.h) for _ in range(16)]
        [x.start() for x in hilos]
        [x.join() for x in hilos]
        self.assertEqual(self.h.escaneos, 1)

    def test_reinicio_es_empezar_de_nuevo(self):
        self.h()
        otra = HuellaDeCodigo(self.e, intervalo=2, reloj=lambda: self.t[0])
        otra()
        self.assertEqual(self.e.llamadas, 2)


class CacheConHuellaTest(unittest.TestCase):
    def cache(self):
        self.e, self.t = Escaner(), [0.0]
        self.h = HuellaDeCodigo(self.e, intervalo=2, reloj=lambda: self.t[0])
        construidos = []

        class D:
            capabilities = {}

            def model_copy(s, update):
                n = D()
                n.capabilities = update["capabilities"]
                return n
        return CacheDashboard(lambda: construidos.append(1) or D(), huella=lambda: "h", codigo=self.h,
                              hoy=lambda: date(2026, 1, 1)), construidos

    def test_peticiones_repetidas_no_reescanean_ni_reconstruyen_y_conservan_la_marca(self):
        c, hechos = self.cache()
        marca, _ = c.dashboard()
        for _ in range(20):
            self.assertEqual(c.dashboard(conocida=marca), (marca, None))
        self.assertEqual((self.h.escaneos, len(hechos)), (1, 1))

    def test_cambio_de_codigo_avisa_de_reiniciar_tras_el_intervalo(self):
        c, _ = self.cache()
        c.dashboard()
        self.e.version = 2
        self.t[0] = 5
        _, datos = c.dashboard()
        self.assertTrue(datos.capabilities["reiniciar"])

    def test_fresco_fuerza_el_escaneo(self):
        c, _ = self.cache()
        c.dashboard()
        self.e.version = 2
        _, datos = c.dashboard(fresco=True)
        self.assertTrue(datos.capabilities["reiniciar"])


if __name__ == "__main__":
    unittest.main()
