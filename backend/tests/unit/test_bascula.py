"""T015: la pestaña Peso del dominio da lo mismo que basculaDatos() de ui/peso.js (casos_bascula.json,
capturados con Node antes del traslado)."""
import json
import unittest
from pathlib import Path

from app.domain.calculations import bascula as bc

CASOS = json.loads((Path(__file__).resolve().parents[1] / "golden" / "casos_bascula.json").read_text(encoding="utf-8"))
MEDICIONES = {
    "vacia": [],
    "una": [{"fecha": "2026-12-01", "peso": 78.4, "grasa": 20.1}],
    "varias": [
        {"fecha": "2026-11-03", "peso": 79.0, "grasa": 21.0, "musculo": 35.2, "agua": 55.0},
        {"fecha": "2026-11-10", "peso": 78.4, "grasa": 20.5, "agua": 55.0},
        {"fecha": "2026-11-17", "peso": 78.4, "grasa": None, "puntuacion": 70, "basal": 1700},
        {"fecha": "2026-12-01", "peso": 77.9, "grasa": 20.2, "musculo": 35.2, "puntuacion": 68, "osea": 3.1, "visceral": 6, "edad": 30},
    ],
    "sinAnterior": [
        {"fecha": "2026-11-03", "peso": 79.0},
        {"fecha": "2026-11-10", "peso": 79.0, "osea": 3.1, "basal": 1650},
    ],
}


class BasculaTest(unittest.TestCase):
    def test_igual_que_basculadatos(self):
        for caso in CASOS:
            with self.subTest(variante=caso["variante"], hoy=caso["hoy"]):
                obtenido = bc.datos_bascula(MEDICIONES[caso["variante"]], caso["hoy"])
                # El IMC es posterior a ui/peso.js (spec 0101): sin datos, su única huella es la columna
                if "columnas" in obtenido:
                    obtenido["columnas"] = [c for c in obtenido["columnas"] if c["clave"] != "imc"]
                self.assertEqual(obtenido, caso["salida"])


class ImcTest(unittest.TestCase):
    def campo(self, *valores):
        mediciones = [{"fecha": f"2026-11-{3 + 7 * i:02d}", "peso": 70.0, "imc": v} for i, v in enumerate(valores)]
        vista = bc.datos_bascula(mediciones, "2026-12-01")
        self.assertIn("imc", [c["clave"] for c in vista["columnas"]])
        return next((c for c in vista["campos"] if c["clave"] == "imc"), None)

    def test_bajar_es_mejora_y_subir_no(self):
        self.assertEqual((self.campo(25.0, 24.6)["dif"], self.campo(25.0, 24.6)["estado"]), (-0.4, "ok"))
        self.assertEqual(self.campo(24.6, 25.0)["estado"], "bad")

    def test_compara_con_la_anterior_que_lo_tiene(self):
        self.assertEqual(self.campo(25.0, None, 25.0)["desde"], "2026-11-03")

    def test_primera_medicion_sin_diferencia(self):
        campo = self.campo(None, 25.0)
        self.assertEqual((campo["dif"], campo["desde"], campo["estado"]), (None, None, None))

    def test_sin_imc_en_la_ultima_no_se_inventa(self):
        self.assertIsNone(self.campo(25.0, None))


class ProximaRevisionTest(unittest.TestCase):
    def test_domingo_salta_al_lunes_siguiente(self):
        self.assertEqual(bc.proximo_lunes("2026-12-06"), "2026-12-07")  # domingo: el lunes siguiente

    def test_lunes_es_él_mismo(self):
        self.assertEqual(bc.proximo_lunes("2026-12-07"), "2026-12-07")


if __name__ == "__main__":
    unittest.main()
