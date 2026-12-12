"""Spec 0096, P4 (T144): propiedades con `hypothesis` (dependencia solo de desarrollo, aprobada por el propietario).

Semilla fija (`derandomize`): la misma ejecución en cada máquina. Cálculos puros, sin base ni red.
"""
import json
import math
import unittest

from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from app.domain.calculations import datos_garmin as dg
from app.repositories import garmin_data
from app.services.proyeccion_vistas import _como_json_de_js

AJUSTES = settings(derandomize=True, max_examples=200, deadline=None, suppress_health_check=[HealthCheck.too_slow])

numeros = st.one_of(st.integers(-10**6, 10**6), st.floats(allow_nan=True, allow_infinity=True, width=64))
json_js = st.recursive(
    st.one_of(st.none(), st.booleans(), st.text(max_size=8), numeros),
    lambda hijos: st.one_of(st.lists(hijos, max_size=5), st.dictionaries(st.text(max_size=5), hijos, max_size=5)),
    max_leaves=25)


def sin_nan(o):
    if isinstance(o, float):
        return not (math.isnan(o) or math.isinf(o))
    if isinstance(o, list):
        return all(sin_nan(v) for v in o)
    if isinstance(o, dict):
        return all(sin_nan(v) for v in o.values())
    return True


class ComoJsonDeJsTest(unittest.TestCase):
    @AJUSTES
    @given(json_js)
    def test_es_idempotente_y_serializable_sin_nan(self, valor):
        una = _como_json_de_js(valor)
        self.assertEqual(json.dumps(_como_json_de_js(una)), json.dumps(una))
        self.assertTrue(sin_nan(una))
        json.dumps(una, allow_nan=False)

    @AJUSTES
    @given(st.lists(numeros, max_size=30))
    def test_los_enteros_no_llevan_punto_cero(self, lista):
        for original, salida in zip(lista, _como_json_de_js(lista)):
            if isinstance(original, float) and original.is_integer():
                self.assertIs(type(salida), int)


DESCRIPTORES = ["sumDuration", "directHeartRate", "directSpeed", "directElevation", "directRunCadence",
                "directPower", "directTimestamp", "sumDistance", "otra"]
valor_muestra = st.one_of(st.none(), st.integers(0, 5000), st.floats(0, 5000, allow_nan=False, allow_infinity=False))


@st.composite
def series(draw):
    claves = draw(st.permutations(DESCRIPTORES).map(lambda p: p[:draw(st.integers(0, len(DESCRIPTORES)))]))
    descriptores = [{"key": k, "metricsIndex": i} for i, k in enumerate(claves)]
    muestras = draw(st.lists(st.lists(valor_muestra, min_size=len(claves), max_size=len(claves) + 2), max_size=400))
    return {"metricDescriptors": descriptores, "activityDetailMetrics": [{"metrics": m} for m in muestras]}


class DetalleProyectadoTest(unittest.TestCase):
    @AJUSTES
    @given(series())
    def test_la_proyeccion_da_la_misma_ficha_que_el_detalle_completo(self, serie):
        completo = {"series": serie, "splits": {"lapDTOs": []}, "ruido": {"a": [1, 2, 3]}}
        self.assertEqual(dg._detalle_de(garmin_data.proyectar_detalle(completo)), dg._detalle_de(completo))


if __name__ == "__main__":
    unittest.main()
