"""Spec 0096, P11: un fallo de la lista de actividades llega al usuario con un mensaje fijo y sin datos de la conexión."""
import unittest

from app.domain.errors import ErrorSincronizacion
from app.services.sync_launcher import Sincronizador, motivo


class FalloDeListaTest(unittest.TestCase):
    def test_el_mensaje_es_fijo_y_no_filtra_la_salida_de_error(self):
        e = "Error: ha fallado la lista de actividades de Garmin; lo demás se ha guardado. Vuelve a ejecutarla."
        m = motivo(e + " token=secreto")
        self.assertIn("lista de actividades", m)
        self.assertNotIn("secreto", m)

    def test_la_api_responde_con_error_y_no_con_ok(self):
        def ejecutar(script, segundos):
            return 1, "Sync INCOMPLETA (7 días)", "Error: ha fallado la lista de actividades de Garmin"
        with self.assertRaises(ErrorSincronizacion) as r:
            Sincronizador(ejecutar)()
        self.assertIn("lista de actividades", str(r.exception))

    def test_tras_el_fallo_se_puede_volver_a_sincronizar(self):
        llamadas = []
        def ejecutar(script, segundos):
            llamadas.append(script)
            return (1, "", "lista de actividades") if len(llamadas) == 1 else (0, "Sync OK (7 días)", "")
        s = Sincronizador(ejecutar)
        with self.assertRaises(ErrorSincronizacion):
            s()
        self.assertEqual(s()["estado"], "ok")
