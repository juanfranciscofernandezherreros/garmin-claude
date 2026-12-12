"""T011: el arranque solo se mide con los puertos libres y con procesos propios."""
import unittest
from unittest import mock

from backend.tests.performance.auditoria import aislamiento, arranque
from backend.tests.performance.auditoria.servicios import Servicios


class PuertosTest(unittest.TestCase):
    def test_libres(self):
        arranque.comprobar_puertos(libre=lambda _: True)

    def test_con_el_dashboard_abierto_no_se_mide(self):
        for ocupado in (5180, 5182):
            with self.subTest(ocupado), self.assertRaises(aislamiento.SinAislamiento):
                arranque.comprobar_puertos(libre=lambda p: p != ocupado)

    def test_con_un_puerto_ocupado_no_lanza_ningun_proceso(self):
        lanzar = mock.Mock()
        with self.assertRaises(aislamiento.SinAislamiento):
            Servicios({}, puerto_api=40123, lanzar=lanzar, libre=lambda _: False).__enter__()
        lanzar.assert_not_called()

    def test_si_un_proceso_muere_al_arrancar_se_cierra_lo_lanzado(self):
        proceso = mock.Mock()
        proceso.stdout.readline.return_value = '{"pid": 1}'
        proceso.poll.return_value = 1
        servicios = Servicios({}, puerto_api=40124, lanzar=lambda *a, **k: proceso, libre=lambda _: True, limite=1)
        with self.assertRaises(RuntimeError):
            servicios.__enter__()
        self.assertEqual(servicios.procesos, [])


if __name__ == "__main__":
    unittest.main()
