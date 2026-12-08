"""T015: las transformaciones del dominio dan lo mismo que la referencia guardada
(referencia.json y casos_datos.json, capturados antes del traslado)."""
import json
import unittest
from datetime import datetime, timezone
from pathlib import Path

from app.domain import plan_formato

from app.domain.calculations import datos_garmin as dg
from backend.tests.golden import referencia

GOLDEN = Path(__file__).resolve().parents[1] / "golden"
CASOS = json.loads((GOLDEN / "casos_datos.json").read_text(encoding="utf-8"))


def calcular(bd):
    plan = referencia.plan_sintetico()
    dg.comprobar_textos(plan)
    filas, detalle, pl = dg.componer(bd, dg.plan_interno(plan_formato.resolver(plan)))
    return json.loads(json.dumps({"D": filas, "X": detalle, "PL": pl}, ensure_ascii=False, default=str))


class EquivalenciaTest(unittest.TestCase):
    def test_referencia_completa(self):
        esperado = json.loads(referencia.SALIDA.read_text(encoding="utf-8"))
        esperado["PL"].pop("coach")
        bd = {"actividades": referencia._actividades(), "detalles": referencia._detalles(),
              "diario": referencia._diario(), "metricas": referencia._metricas(),
              "pesos": {"garmin": {"2026-11-25": 71.0, "2026-12-01": 70.6}, "manual": {"2026-12-03": 70.4}},
              "bascula": [], "sync": None}
        self.assertEqual(calcular(bd), esperado)

    def test_huecos_y_casos_limite(self):
        for nombre, caso in CASOS.items():
            with self.subTest(caso=nombre):
                self.assertEqual(calcular(caso["bd"]), caso["salida"])


class PlanTest(unittest.TestCase):
    def test_faltan_textos(self):
        with self.assertRaisesRegex(dg.PlanInvalido, "objetivo, bloques"):
            dg.comprobar_textos({"textos": {"semana_tipo": 1, "sin_deficit": 1}})

    def test_detalle_sin_numero_de_semana(self):
        with self.assertRaisesRegex(dg.PlanInvalido, "números de semana"):
            dg.plan_interno({"detalle": {"uno": 1}})

    def test_sincronizacion_en_hora_local(self):
        momento = datetime(2026, 12, 8, 10, 30, tzinfo=timezone.utc)
        bd = dict(CASOS["vacio"]["bd"], sync=momento)
        _, _, pl = dg.componer(bd, {})
        self.assertEqual(pl["sync"], momento.astimezone().strftime("%Y-%m-%dT%H:%M"))


if __name__ == "__main__":
    unittest.main()
