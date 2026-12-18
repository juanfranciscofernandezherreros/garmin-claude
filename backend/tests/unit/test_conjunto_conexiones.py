"""P12 (T060-T062): conexiones reutilizables de la API, con conexiones falsas: ni red ni base."""
import threading
import unittest
from unittest import mock

from app.domain.errors import PlanError
from app.repositories import connection


class Falsa:
    def __init__(self, rota=False):
        self.ordenes, self.cerrada, self.rota = [], False, rota

    def run(self, sql, **kw):
        self.ordenes.append(sql)
        if self.rota or (sql == "ROLLBACK" and getattr(self, "falla_rollback", False)):
            raise ConnectionError("rota")
        return []

    def close(self):
        self.cerrada = True


class Fabrica:
    def __init__(self):
        self.hechas = []

    def __call__(self):
        c = Falsa()
        self.hechas.append(c)
        return c


class ConjuntoTest(unittest.TestCase):
    def conjunto(self, **k):
        self.fabrica = Fabrica()
        return connection.Conjunto(abrir=self.fabrica, **k)

    def test_se_reutiliza_y_se_deshace_lo_pendiente(self):
        c = self.conjunto()
        a = c.adquirir()
        a.run("BEGIN")
        a.close()
        b = c.adquirir()
        b.close()
        self.assertEqual(len(self.fabrica.hechas), 1)
        self.assertEqual(c.estadisticas["reutilizadas"], 1)
        self.assertEqual(self.fabrica.hechas[0].ordenes[:2], ["BEGIN", "ROLLBACK"])

    def test_close_es_idempotente_y_una_prestada_devuelta_no_se_usa(self):
        c = self.conjunto()
        a = c.adquirir()
        a.close()
        a.close()
        with self.assertRaises(PlanError):
            a.run("SELECT 1")
        self.assertEqual(len(c._libres), 1)

    def test_agotamiento(self):
        c = self.conjunto(maximo=2, espera=0.05)
        c.adquirir(), c.adquirir()
        with self.assertRaises(PlanError):
            c.adquirir()
        self.assertEqual(c.estadisticas["esperas_agotadas"], 1)

    def test_al_devolver_se_despierta_a_quien_espera(self):
        c = self.conjunto(maximo=1, espera=5)
        a = c.adquirir()
        resultado = []
        hilo = threading.Thread(target=lambda: resultado.append(c.adquirir()))
        hilo.start()
        a.close()
        hilo.join(3)
        self.assertEqual(len(resultado), 1)
        self.assertEqual(len(self.fabrica.hechas), 1)

    def test_si_el_rollback_falla_se_descarta(self):
        c = self.conjunto()
        a = c.adquirir()
        self.fabrica.hechas[0].falla_rollback = True
        a.close()
        self.assertTrue(self.fabrica.hechas[0].cerrada)
        c.adquirir().close()
        self.assertEqual(len(self.fabrica.hechas), 2)

    def test_reconexion_si_la_inactiva_esta_rota(self):
        reloj = [0.0]
        c = self.conjunto(caduca=10, reloj=lambda: reloj[0])
        c.adquirir().close()
        self.fabrica.hechas[0].rota = True
        reloj[0] = 100
        c.adquirir().close()
        self.assertEqual(len(self.fabrica.hechas), 2)
        self.assertTrue(self.fabrica.hechas[0].cerrada)

    def test_un_fallo_al_abrir_no_gasta_sitio(self):
        c = connection.Conjunto(abrir=mock.Mock(side_effect=PlanError("no")), maximo=1, espera=0.05)
        for _ in range(3):
            with self.assertRaises(PlanError):
                c.adquirir()

    def test_cerrar_cierra_las_libres_y_las_prestadas_al_volver(self):
        c = self.conjunto()
        a, b = c.adquirir(), c.adquirir()
        a.close()
        c.cerrar()
        self.assertTrue(self.fabrica.hechas[0].cerrada)
        b.close()
        self.assertTrue(self.fabrica.hechas[1].cerrada)
        with self.assertRaises(PlanError):
            c.adquirir()

    def test_concurrencia_nunca_pasa_del_maximo_y_no_comparte_prestadas(self):
        c = self.conjunto(maximo=3, espera=10)
        dentro, pico, repetidas, cerrojo = [], [0], [], threading.Lock()

        def tarea():
            for _ in range(20):
                p = c.adquirir()
                with cerrojo:
                    if p._con in dentro:
                        repetidas.append(1)
                    dentro.append(p._con)
                    pico[0] = max(pico[0], len(dentro))
                with cerrojo:
                    dentro.remove(p._con)
                p.close()
        hilos = [threading.Thread(target=tarea) for _ in range(8)]
        [h.start() for h in hilos]
        [h.join(20) for h in hilos]
        self.assertEqual((repetidas, pico[0] <= 3, len(self.fabrica.hechas) <= 3), ([], True, True))

    def test_dos_usuarios_sinteticos_no_comparten_estado(self):
        """La conexión no guarda el usuario: cada petición lo lee de nuevo y empieza sin transacción."""
        c = self.conjunto(maximo=1)
        uno = c.adquirir()
        uno.run("BEGIN")
        uno.close()
        dos = c.adquirir()
        dos.close()
        desbloquear = "SELECT pg_advisory_unlock_all()"  # spec 0106: ningún candado pasa a la siguiente petición
        self.assertEqual(self.fabrica.hechas[0].ordenes, ["BEGIN", "ROLLBACK", desbloquear, "ROLLBACK", desbloquear])


class CicloTest(unittest.TestCase):
    def tearDown(self):
        connection.cerrar_conjunto()

    def test_sin_conjunto_conectar_abre_una_normal(self):
        with mock.patch.object(connection, "_abrir", return_value="normal"):
            self.assertEqual(connection.conectar(), "normal")

    def test_con_conjunto_conectar_presta(self):
        connection.iniciar_conjunto(abrir=Falsa)
        p = connection.conectar()
        self.assertIsInstance(p, connection.Prestada)
        p.close()

    def test_cerrar_conjunto_vuelve_al_modo_de_consola(self):
        connection.iniciar_conjunto(abrir=Falsa)
        connection.cerrar_conjunto()
        with mock.patch.object(connection, "_abrir", return_value="normal"):
            self.assertEqual(connection.conectar(), "normal")


if __name__ == "__main__":
    unittest.main()
