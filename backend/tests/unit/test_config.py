"""T010: configuración y registro sin secretos. Sin servicios reales."""
import unittest

from app.config import settings as s
from app.config.logging import redactar


class ConfiguracionTest(unittest.TestCase):
    def test_valores_por_defecto(self):
        self.assertEqual(s.Ajustes.desde_entorno({}).nivel_log, "INFO")

    def test_nivel_valido_se_normaliza(self):
        self.assertEqual(s.Ajustes.desde_entorno({"GARMIN_API_LOG": " debug "}).nivel_log, "DEBUG")

    def test_nivel_invalido_falla(self):
        with self.assertRaises(ValueError):
            s.Ajustes.desde_entorno({"GARMIN_API_LOG": "TRACE"})

    def test_solo_loopback_y_frontend_local(self):
        self.assertEqual(s.HOSTS_PERMITIDOS, frozenset({"127.0.0.1", "localhost"}))
        self.assertNotIn("*", s.ORIGENES_PERMITIDOS)
        self.assertTrue(all(o.startswith("http://") and ":5180" in o for o in s.ORIGENES_PERMITIDOS))

    def test_limites_actuales(self):
        self.assertEqual(s.MAXIMO_TEXTO, 2000)
        self.assertEqual(s.MAXIMO_CUERPO_BYTES, 20000)


class RedaccionTest(unittest.TestCase):
    def test_oculta_la_contrasena_de_una_cadena(self):
        texto = "fallo con postgresql://usuario:claveSecreta%3F@db.ejemplo:5432/garmin"
        salida = redactar(texto)
        self.assertNotIn("claveSecreta", salida)
        self.assertIn("postgresql://usuario:***@db.ejemplo", salida)

    def test_no_toca_texto_sin_cadena(self):
        self.assertEqual(redactar("sin datos"), "sin datos")


if __name__ == "__main__":
    unittest.main()
