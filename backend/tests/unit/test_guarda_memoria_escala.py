"""Spec 0096, T193 (P29): la guarda de memoria de la capa escala, con valores fijos."""
import unittest

from tests.performance.auditoria import escala


class GuardaMemoriaTest(unittest.TestCase):
    def test_cabe_con_memoria_de_sobra(self):
        self.assertIsNone(escala.cabe(5000, 8_000_000_000))

    def test_no_cabe_si_pasa_del_80_por_ciento_de_lo_libre(self):
        libre = 6_000_000_000  # 20 000 actividades piden 6 GB y solo se permite el 80 % de lo libre
        motivo = escala.cabe(20_000, libre)
        self.assertIsNotNone(motivo)
        self.assertIn("GB", motivo)

    def test_limite_exacto_del_80_por_ciento(self):
        libre = 7_500_000_000  # 80 % = 6 GB: pedir exactamente 6 GB cabe, un poco más no
        self.assertIsNone(escala.cabe(20_000, libre))
        self.assertIsNotNone(escala.cabe(20_001, libre))

    def test_memoria_desconocida_no_bloquea(self):
        self.assertIsNone(escala.cabe(20_000, None))

    def test_constante_no_baja_de_lo_medido(self):
        self.assertGreaterEqual(escala.MEMORIA_POR_ACTIVIDAD, 280_000)  # máximo observado en T192


if __name__ == "__main__":
    unittest.main()
