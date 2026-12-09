"""T054 (SC-011): latencia local de la API con datos inventados. Sin red, sin base y sin Garmin.

Llama a la aplicación ASGI directamente: mide el cálculo y la serialización, no la red ni la lectura de la base.
La respuesta del dashboard se compone en cada petición, como en la aplicación real.
Con GARMIN_VER_TIEMPOS=1 escribe las medidas, para comparar con la referencia antes de retirar el camino anterior.
"""
import os
import statistics
import time
import unittest

from app.main import crear_app
from backend.tests.contract.test_dashboard import Memoria, llamar
from backend.tests.integration.entradas_sinteticas import respuesta_inventada

LIMITES = {"/api/v1/health": 0.1, "/api/v1/dashboard": 2.0}
REPETICIONES = 7


class LatenciaLocalTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = crear_app(dashboard=respuesta_inventada, notas=Memoria(["fecha", "texto"]),
                            comidas=Memoria(["fecha", "momento", "texto"]))

    def mediana(self, ruta):
        llamar(self.app, "GET", ruta)  # la primera carga módulos: no cuenta
        tiempos = []
        for _ in range(REPETICIONES):
            antes = time.perf_counter()
            estado = llamar(self.app, "GET", ruta)[0]
            tiempos.append(time.perf_counter() - antes)
            self.assertEqual(estado, 200)
        valor = statistics.median(tiempos)
        if os.environ.get("GARMIN_VER_TIEMPOS"):
            print(f"{ruta}: {valor * 1000:.1f} ms")
        return valor

    def test_health_y_dashboard_dentro_del_limite(self):
        for ruta, limite in LIMITES.items():
            with self.subTest(ruta):
                self.assertLess(self.mediana(ruta), limite)


if __name__ == "__main__":
    unittest.main()
