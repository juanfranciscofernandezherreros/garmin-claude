"""T028: cómo se comporta hoy la sincronización ante cada caso, con el Garmin falso y la base desechable."""
import socket
import subprocess
import sys
import threading
import unittest

from backend.tests.performance.auditoria import aislamiento, sync
from backend.tests.performance.auditoria.test_aislamiento import HAY_POSTGRES


@unittest.skipUnless(HAY_POSTGRES, "no están los programas de PostgreSQL")
class SincronizacionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.instancia = aislamiento.Instancia().__enter__()
        cls.addClassCleanup(cls.instancia.cerrar)
        banco = sync.Banco(cls.instancia, pausas=False)
        cls.banco = banco.__enter__()
        cls.addClassCleanup(banco.__exit__, None, None, None)

    def setUp(self):
        self.banco.vaciar()
        sync.GarminFalso.reiniciar(sync.lista_inicial())

    def test_no_hay_garmin_de_verdad_ni_red(self):
        self.assertIs(sys.modules["garminconnect"].Garmin, sync.GarminFalso)
        with self.assertRaises(aislamiento.SinAislamiento):
            socket.create_connection(("192.0.2.1", 443), timeout=1)

    def test_solo_lee_de_garmin(self):
        self.banco.completa()
        self.assertTrue(all(n == "login" or n.startswith("get_") for n in sync.GarminFalso.llamadas))
        with self.assertRaises(AssertionError):
            sync.GarminFalso().upload_workout

    def test_primera_incremental_y_repetir_sin_duplicar(self):
        self.banco.completa()
        primera = self.banco.filas()
        self.assertEqual(primera["actividades"], sync.ACTIVIDADES)
        self.banco.completa()
        self.assertEqual(self.banco.filas(), primera)
        sync.GarminFalso.actividades.append(sync.actividad(1001, 0))
        self.banco.completa()
        self.assertEqual(self.banco.filas()["actividades"], sync.ACTIVIDADES + 1)

    def test_las_pausas_se_cuentan_aunque_no_se_cumplan(self):
        tiempos = self.banco.completa()
        self.assertGreater(tiempos["pausas_pedidas"], 10_000)
        self.assertEqual(tiempos["pausas_del_producto"], 0)
        self.assertLess(tiempos["total"], tiempos["pausas_pedidas"])

    def test_un_fallo_suelto_deja_hueco_y_la_siguiente_lo_rellena(self):
        sync.GarminFalso.fallan = {"get_sleep_data"}
        self.banco.completa()
        sueno = lambda: self.banco.sql("SELECT count(*) FROM garmin.diario WHERE tipo = 'sleep'")[0][0]
        self.assertEqual(sueno(), 0)
        sync.GarminFalso.fallan = set()
        self.banco.completa()
        self.assertGreater(sueno(), 0)

    def test_tiempo_agotado_en_la_lista_no_toca_las_actividades_y_no_reintenta(self):
        sync.GarminFalso.caducan = {"get_activities_by_date"}
        with self.assertRaises(SystemExit):  # spec 0096, P11: ya no termina «bien»
            self.banco.completa()
        self.assertEqual(self.banco.filas()["actividades"], 0)
        self.assertEqual(sync.GarminFalso.llamadas.count("get_activities_by_date"), 1)


class UnaALaVezTest(unittest.TestCase):
    """La API: una sincronización a la vez y con límite de tiempo (app/services/sync_launcher.py)."""

    def test_la_segunda_a_la_vez_se_rechaza(self):
        from app.domain.errors import Conflicto
        from app.services.sync_launcher import Sincronizador
        dentro, soltar, resultados = threading.Event(), threading.Event(), []

        def ejecutar(script, quedan):
            dentro.set()
            soltar.wait(10)
            return 0, "Sync OK (inventada)", ""

        s = Sincronizador(ejecutar=ejecutar)
        hilo = threading.Thread(target=lambda: resultados.append(s()))
        hilo.start()
        self.assertTrue(dentro.wait(10))
        with self.assertRaises(Conflicto):
            s()
        soltar.set()
        hilo.join(10)
        self.assertEqual(resultados[0]["estado"], "ok")
        self.assertEqual(s()["estado"], "ok")  # al terminar, vuelve a admitir otra

    def test_si_tarda_demasiado_se_corta_con_un_mensaje_fijo(self):
        from app.domain.errors import ErrorSincronizacion
        from app.services.sync_launcher import TARDA, Sincronizador

        def ejecutar(script, quedan):
            raise subprocess.TimeoutExpired(script, quedan)

        with self.assertRaises(ErrorSincronizacion) as e:
            Sincronizador(ejecutar=ejecutar)()
        self.assertEqual(str(e.exception), TARDA)


if __name__ == "__main__":
    unittest.main()
