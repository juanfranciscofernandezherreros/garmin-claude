"""Spec 0095 (T020): el flujo de sincronización solo llama a garmin_sync.py y garmin_details.py. Sin Garmin ni red."""
import contextlib
import io
import unittest
from unittest import mock

from app.cli import dashboard_al_dia


class Salida(io.StringIO):
    def reconfigure(self, **_):
        pass


class SincronizacionTest(unittest.TestCase):
    def ejecutar(self, salidas):
        llamadas = []

        def falso(cmd, enseñar=True):
            llamadas.append(cmd[-1].rsplit("\\", 1)[-1].rsplit("/", 1)[-1])
            return salidas.get(llamadas[-1], (0, []))

        with mock.patch.object(dashboard_al_dia, "ejecutar", falso), contextlib.redirect_stdout(Salida()):
            return dashboard_al_dia.main(), llamadas

    def test_solo_sincroniza_y_baja_detalles(self):
        codigo, llamadas = self.ejecutar({"garmin_sync.py": (0, ["Sync OK: 3 nuevas"]), "garmin_details.py": (0, ["Listo"])})
        self.assertEqual((codigo, llamadas), (0, ["garmin_sync.py", "garmin_details.py"]))

    def test_nunca_pide_borrar_actividades(self):
        órdenes = []
        with mock.patch.object(dashboard_al_dia, "ejecutar", lambda cmd, enseñar=True: (órdenes.append(cmd) or (0, []))), \
                contextlib.redirect_stdout(Salida()):
            dashboard_al_dia.main()
        self.assertTrue(all("--borrar-eliminadas" not in c and len(c) == 2 for c in órdenes))

    def test_un_fallo_de_sync_no_baja_detalles_y_sale_con_error(self):
        codigo, llamadas = self.ejecutar({"garmin_sync.py": (1, ["falta garmin_login"])})
        self.assertEqual((codigo, llamadas), (1, ["garmin_sync.py"]))

    def test_no_queda_ningun_paso_de_generacion(self):
        for nombre in ("paso_generar", "paso_abrir", "paso_codigo", "abrir_dashboard"):
            self.assertFalse(hasattr(dashboard_al_dia, nombre), nombre)


if __name__ == "__main__":
    unittest.main()
