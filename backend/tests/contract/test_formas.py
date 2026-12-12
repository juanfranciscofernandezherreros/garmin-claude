"""Las respuestas sintéticas caben en las formas que el OpenAPI declara para sus datos (spec 0093, FR-004)."""
import json
import unittest
from pathlib import Path

from pydantic import TypeAdapter

from app.schemas.formas import PROPIEDADES

FIXTURES = Path(__file__).resolve().parents[3] / "frontend" / "tests" / "fixtures"
FICHEROS = {"DashboardResponse": "dashboard", "VistasResponse": "vistas", "PlanResponse": "plan",
            "ComparacionResponse": "comparacion"}


class FormasTest(unittest.TestCase):
    def test_los_fixtures_caben_en_las_formas(self):
        vistos = 0
        for juego in ("completo", "minimo"):
            for respuesta, propiedades in PROPIEDADES.items():
                if respuesta == "DetalleActividadResponse":  # una respuesta por actividad (spec 0096, P33)
                    fichas = json.loads((FIXTURES / juego / "fichas.json").read_text(encoding="utf-8"))["cuerpo"]["fichas"]
                    for ident, ficha in fichas.items():
                        with self.subTest(juego=juego, respuesta=respuesta, actividad=ident):
                            TypeAdapter(propiedades["detalle"]).validate_python(ficha["detalle"])
                            vistos += 1
                    continue
                fichero = FIXTURES / juego / f"{FICHEROS[respuesta]}.json"
                if not fichero.exists():
                    continue
                cuerpo = json.loads(fichero.read_text(encoding="utf-8"))["cuerpo"]
                for nombre, tipo in propiedades.items():
                    with self.subTest(juego=juego, respuesta=respuesta, propiedad=nombre):
                        TypeAdapter(tipo).validate_python(cuerpo[nombre])
                        vistos += 1
        self.assertGreater(vistos, 0)


if __name__ == "__main__":
    unittest.main()
