"""Spec 0100 (T036): confirmación, idempotencia, reintento seguro e incertidumbre, con dobles en memoria."""
import unittest

from app.domain.errors import Conflicto, ReglaIncumplida
from app.services.comparacion_plan_garmin import Comparador
from app.services.sincronizacion_plan import SincronizadorPlan
from backend.tests.fixtures.plan_garmin import DESDE, HASTA, local
from backend.tests.unit.dobles_plan_garmin import GarminPlanFalso, RegistroMemoria, RepoPlanMemoria, sin_red
from backend.tests.unit.test_publicacion_entrenamiento import error_http


class SincronizacionTest(unittest.TestCase):
    def setUp(self):
        sin_red(self)

    def montar(self, sesion=None, **garmin):
        """Una sesión solo en el plan, ya comparada, lista para preparar su creación en Garmin."""
        self.sesion = sesion or local("2099-03-02")
        self.plan, self.registro = RepoPlanMemoria([self.sesion]), RegistroMemoria()
        self.plan.guardar_descarga(DESDE, HASTA, [])
        self.garmin = GarminPlanFalso(**garmin)
        self.servicio = SincronizadorPlan(self.plan, self.registro, self.garmin)
        diferencia, = Comparador(self.plan, self.registro).comparar(DESDE, HASTA)["diferencias"]
        return self.servicio.preparar([(diferencia["id"], "conservar_plan")])

    def confirmar(self, preparada):
        return self.servicio.confirmar([o["id"] for o in preparada["operaciones"]], preparada["escriturasGarmin"],
                                       True)["operaciones"][0]

    def test_preparar_no_llama_a_garmin_y_sin_confirmacion_no_se_escribe(self):
        preparada = self.montar()
        self.assertEqual((preparada["escriturasGarmin"], self.garmin.conexiones), (1, 0))
        ids = [o["id"] for o in preparada["operaciones"]]
        with self.assertRaises(ReglaIncumplida):
            self.servicio.confirmar(ids, 1, None)
        with self.assertRaises(ReglaIncumplida):
            self.servicio.confirmar(ids, 0, True)
        self.assertEqual(self.garmin.cliente.escrituras, [])

    def test_crea_una_vez_y_no_se_repite(self):
        preparada = self.montar()
        self.assertEqual(self.confirmar(preparada)["estado"], "aplicada")
        with self.assertRaises(Conflicto):
            self.confirmar(preparada)
        self.assertEqual([e[0] for e in self.garmin.cliente.escrituras], ["subir", "programar"])

    def test_sin_respuesta_queda_incierta_y_no_se_reenvia(self):
        preparada = self.montar(upload_workout=TimeoutError("texto que no debe salir"))
        hecha = self.confirmar(preparada)
        self.assertEqual(hecha["estado"], "incierta")
        self.assertNotIn("texto que no debe salir", hecha["resultado"])
        with self.assertRaises(Conflicto):
            self.servicio.reintentar(hecha["id"])
        with self.assertRaises(Conflicto):
            self.confirmar(preparada)
        self.assertEqual(self.garmin.cliente.escrituras, [])

    def test_solo_lo_rechazado_vuelve_a_pendiente(self):
        hecha = self.confirmar(self.montar(upload_workout=error_http(400)))
        self.assertEqual(hecha["estado"], "rechazada")
        self.assertEqual(self.servicio.reintentar(hecha["id"])["estado"], "pendiente")
        self.assertEqual(self.garmin.cliente.escrituras, [])

    def test_sin_sesion_no_se_escribe_nada(self):
        hecha = self.confirmar(self.montar(sin_sesion=True))
        self.assertEqual(hecha["estado"], "error")

    def test_si_el_plan_cambia_antes_de_confirmar_se_rechaza(self):
        preparada = self.montar()
        self.plan.sesiones[self.sesion["id"]]["titulo"] = "Otra cosa"
        self.assertEqual(self.confirmar(preparada)["estado"], "rechazada")
        self.assertEqual(self.garmin.cliente.escrituras, [])

    def test_apuntar_a_mano_no_reenvia(self):
        hecha = self.confirmar(self.montar(upload_workout=TimeoutError()))
        self.assertEqual(self.servicio.resolver(hecha["id"], "manual", "aplicada")["estado"], "resuelta")
        self.assertEqual(self.garmin.cliente.escrituras, [])


if __name__ == "__main__":
    unittest.main()
