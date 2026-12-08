"""T015: los datos de Forma del dominio dan lo mismo que ui/forma.js
(casos_forma.json, capturados con Node antes del traslado, con el reloj en 2026-12-08)."""
import json
import unittest
from pathlib import Path

from app.domain.calculations import forma_datos as fd

CASOS = json.loads((Path(__file__).resolve().parents[1] / "golden" / "casos_forma.json")
                   .read_text(encoding="utf-8"))["salida"]
HOY = "2026-12-08"


class PlanTest(unittest.TestCase):
    def comprobar(self, seccion, funcion):
        for caso in CASOS[seccion]:
            with self.subTest(caso=caso["nombre"]):
                self.assertEqual(funcion(caso["PL"]), caso["salida"])

    def test_umbral(self):
        self.comprobar("umbral", fd.umbral_datos)

    def test_estado(self):
        self.comprobar("estado", fd.estado_datos)

    def test_equilibrio(self):
        self.comprobar("equilibrio", fd.equilibrio_datos)

    def test_zapatillas(self):
        self.comprobar("zapatillas", fd.zapatillas_datos)

    def test_vo2(self):
        self.comprobar("vo2", lambda pl: fd.vo2_datos(pl, HOY))

    def test_prediccion(self):
        self.comprobar("pred", lambda pl: fd.prediccion_datos(pl, HOY))


class ActividadesTest(unittest.TestCase):
    def test_series(self):
        for caso in CASOS["carreras"]:
            with self.subTest(caso=caso["nombre"]):
                self.assertEqual(fd.carreras_series(caso["D"]), caso["series"])

    def test_marcas(self):
        for caso in CASOS["marcas"]:
            with self.subTest(caso=caso["nombre"]):
                self.assertEqual(fd.marcas_datos(caso["D"]), caso["salida"])


class AuxiliaresTest(unittest.TestCase):
    def test_nivel_sueno(self):
        for caso in CASOS["nivelSueno"]:
            with self.subTest(puntos=caso["s"]):
                self.assertEqual(fd.nivel_sueno(caso["s"]), caso["salida"])

    def test_traducciones(self):
        for caso in CASOS["traducir"]:
            with self.subTest(codigo=caso["codigo"]):
                self.assertEqual(fd.traducir_garmin(getattr(fd, caso["tabla"]), caso["codigo"]), caso["salida"])

    def test_registro_de_hace(self):
        for caso in CASOS["ago"]:
            with self.subTest(caso=caso["nombre"]):
                self.assertEqual(fd.registro_de_hace(caso["A"], caso["n"], HOY), caso["salida"])

    def test_puntos_umbral(self):
        lt = CASOS["umbral"][0]["PL"]["lt"]
        for caso in CASOS["ltPts"]:
            with self.subTest(clave=caso["k"]):
                self.assertEqual(fd.puntos_umbral({"lt": lt}, caso["k"]), caso["salida"])


if __name__ == "__main__":
    unittest.main()
