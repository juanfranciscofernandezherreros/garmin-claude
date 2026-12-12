"""Spec 0096, P31 (T196): componer no copia sus entradas por JSON y tampoco las modifica."""
import copy
import json
import unittest
from datetime import datetime

from backend.tests.golden import referencia as r
from app.services import proyeccion_vistas, vistas_service


def _tipos_no_json(o, hallados):
    if isinstance(o, dict):
        for k, v in o.items():
            if type(k) is not str:
                hallados.add(f"clave {type(k).__name__}")
            _tipos_no_json(v, hallados)
    elif isinstance(o, list):
        for v in o:
            _tipos_no_json(v, hallados)
    elif type(o) not in (str, int, float, bool, type(None)):
        hallados.add(type(o).__name__)


class ComponerSinCopiaTest(unittest.TestCase):
    def entradas(self):
        bd = {"actividades": r._actividades(), "detalles": r._detalles(), "diario": r._diario(),
              "metricas": r._metricas(), "pesos": {"garmin": {"2026-11-25": 71.0}, "manual": {}}, "bascula": [],
              "sync": None}
        with r._hoy_fijo():
            out = r.componer(bd, r.plan_sintetico())
        return out["D"], out["X"], out["PL"]

    def test_las_entradas_son_json_llano(self):
        hallados = set()
        _tipos_no_json(list(self.entradas()), hallados)
        self.assertEqual(hallados, set())

    def test_no_modifica_las_entradas_y_da_lo_mismo_que_con_copia(self):
        D, X, PL = self.entradas()
        antes = copy.deepcopy([D, X, PL])
        momento = datetime(2026, 12, 8, 10, 0)
        sin_copia = vistas_service.componer(D, X, PL, momento)
        self.assertEqual([D, X, PL], antes)
        copiado = json.loads(json.dumps(antes, ensure_ascii=False))
        con_copia = {**sin_copia, "views": proyeccion_vistas.proyectar(
            *copiado[:2], copiado[2], momento.strftime("%Y-%m-%dT%H:%M"), momento.date().isoformat(), normalizado=True)}
        for clave in con_copia["views"]:
            if clave in sin_copia["views"] and clave not in ("peso", "articulos", "coherencia"):
                self.assertEqual(json.dumps(sin_copia["views"][clave], sort_keys=True),
                                 json.dumps(con_copia["views"][clave], sort_keys=True), clave)


if __name__ == "__main__":
    unittest.main()
