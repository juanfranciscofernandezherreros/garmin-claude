"""Spec 0091: reglas de las rutas nuevas (peso, báscula y entradas del plan). DATOS INVENTADOS, todo en memoria."""
import unittest

from app.main import crear_app
from app.repositories.garmin_data import valores_bascula
from backend.tests.contract.test_dashboard import MemoriaPeso, llamar
from backend.tests.contract.test_plan_sync import VERSION_VIEJA, RepoMemoria, ServicioPlan

FECHA = "2026-01-05"
ENTRADA = {"t": "e", "label": "Inventado", "km": 5, "w": 0}


class Base(unittest.TestCase):
    def setUp(self):
        self.peso, self.repo = MemoriaPeso(), RepoMemoria()
        self.app = crear_app(peso=self.peso, plan=ServicioPlan(self.repo))

    def pedir(self, metodo, ruta, cuerpo=None, estado=200):
        r = llamar(self.app, metodo, "/api/v1/" + ruta, cuerpo)
        self.assertEqual(r[0], estado, r[2])
        return r[2]


class PesoTest(Base):
    def test_poner_listar_y_borrar(self):
        self.assertEqual(self.pedir("PUT", "peso/" + FECHA, {"kg": 70.46}), {"fecha": FECHA, "origen": "manual", "kg": 70.5})
        self.assertEqual(self.pedir("GET", "peso")["items"], [{"fecha": FECHA, "origen": "manual", "kg": 70.5}])
        self.assertEqual(self.pedir("DELETE", "peso/" + FECHA), {"fecha": FECHA})
        self.pedir("DELETE", "peso/" + FECHA, estado=404)

    def test_fecha_futura_o_mala_y_peso_fuera_de_rango_no_escriben(self):
        for ruta, cuerpo in (("peso/2999-01-01", {"kg": 70}), ("peso/ayer", {"kg": 70}), ("peso/" + FECHA, {"kg": 20})):
            with self.subTest(ruta=ruta):
                self.pedir("PUT", ruta, cuerpo, estado=400)
        self.assertEqual(self.peso.pesos, {})


class BasculaTest(Base):
    def test_lo_que_no_llega_se_conserva_y_el_peso_queda_apuntado(self):
        self.pedir("PUT", "bascula/" + FECHA, {"peso": 70, "grasa": 20})
        medicion = self.pedir("PUT", "bascula/" + FECHA, {"agua": 55})
        self.assertEqual((medicion["peso"], medicion["grasa"], medicion["agua"]), (70, 20, 55))
        self.assertEqual(self.peso.pesos, {FECHA: 70})
        self.pedir("DELETE", "bascula/" + FECHA)
        self.assertEqual(self.peso.pesos, {FECHA: 70})  # el pesaje a mano se conserva
        self.pedir("DELETE", "bascula/" + FECHA, estado=404)

    def test_el_imc_se_completa_solo_y_se_redondea(self):
        self.pedir("PUT", "bascula/" + FECHA, {"peso": 70})
        medicion = self.pedir("PUT", "bascula/" + FECHA, {"imc": 24.66})
        self.assertEqual((medicion["peso"], medicion["imc"]), (70, 24.7))
        self.assertEqual(self.pedir("PUT", "bascula/" + FECHA, {"agua": 55})["imc"], 24.7)

    def test_imc_no_valido_no_escribe(self):
        for valor, estado in ((9.9, 400), (80.1, 400), ("25", 422)):
            with self.subTest(valor=valor):
                self.pedir("PUT", "bascula/" + FECHA, {"imc": valor}, estado=estado)
        self.assertEqual(self.peso.basculas, {})

    def test_la_orden_admite_coma_decimal(self):
        self.assertEqual(valores_bascula(["imc=24,6"]), {"imc": 24.6})

    def test_valores_no_validos_no_escriben(self):
        for cuerpo, estado in (({}, 400), ({"grasa": 99}, 400), ({"inventado": 1}, 422)):
            with self.subTest(cuerpo=cuerpo):
                self.pedir("PUT", "bascula/" + FECHA, cuerpo, estado=estado)
        self.pedir("PUT", "bascula/2999-01-01", {"grasa": 20}, estado=400)
        self.assertEqual(self.peso.basculas, {})


class PlanEntradaTest(Base):
    def version(self):
        return self.pedir("GET", "plan")["version"]

    def test_crear_y_borrar_una_entrada(self):
        vieja = self.version()
        nueva = self.pedir("PUT", "plan/dias/2099-03-04", {"datos": ENTRADA, "expected_version": vieja})["version"]
        self.assertNotEqual(nueva, vieja)
        self.assertIn("2099-03-04", self.repo.plan["dias"])
        self.pedir("DELETE", "plan/dias/2099-03-04?expected_version=" + nueva)
        self.assertNotIn("2099-03-04", self.repo.plan["dias"])

    def test_version_vieja_o_entrada_que_no_existe_no_escriben(self):
        antes = self.repo.plan
        self.pedir("PUT", "plan/dias/2099-03-04", {"datos": ENTRADA, "expected_version": VERSION_VIEJA}, estado=409)
        self.pedir("DELETE", "plan/dias/2099-03-04?expected_version=" + self.version(), estado=404)
        self.pedir("DELETE", "plan/dias/2099-03-04", estado=422)  # sin versión
        self.pedir("PUT", "plan/otra/x", {"datos": ENTRADA, "expected_version": self.version()}, estado=422)
        self.assertIs(self.repo.plan, antes)


if __name__ == "__main__":
    unittest.main()
