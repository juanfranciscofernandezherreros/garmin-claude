"""Spec 0096, P3-B: la validación del plan es de dominio puro y da lo mismo que `comprobar.py plan`."""
import contextlib
import copy
import io
import unittest
from pathlib import Path

import comprobar
from app.domain import plan_validacion
from app.repositories import plan_codigo, training_plan
from backend.tests.golden import referencia

RAIZ = Path(comprobar.ROOT)
PLAN = referencia.plan_sintetico()
PLAN["dias"] = {PLAN["semanas"][0]["lunes"]: {"t": next(iter(plan_codigo.leer().tipos)), "label": "Día", "w": 0}}
REF = plan_codigo.leer()


def validar(plan):
    return plan_validacion.validar(plan, REF.tipos, REF.ts, REF.tf, REF.origen)


def por_comprobar(plan):
    salida = io.StringIO()
    with contextlib.redirect_stdout(salida):
        codigo = comprobar.plan(datos=plan)
    return codigo, [l.strip() for l in salida.getvalue().splitlines() if "ERROR" in l or "AVISO" in l]


class ValidacionPlanTest(unittest.TestCase):
    def test_el_plan_sintetico_es_valido_y_no_escribe_nada(self):
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            r = validar(PLAN)
            valido = training_plan.es_valido(PLAN)
        self.assertEqual(r.errores, [])
        self.assertTrue(valido)
        self.assertEqual(salida.getvalue(), "")

    def test_lee_las_referencias_del_codigo(self):
        self.assertTrue(REF.tipos)
        self.assertTrue(REF.ts)
        self.assertEqual(REF.origen, "plan.js")

    def test_cada_fallo_da_el_mismo_error_que_comprobar_py(self):
        casos = {
            "carrera sin nombre": lambda p: p["carreras"][0].pop("nombre"),
            "lunes que no es lunes": lambda p: p["semanas"][0].update(lunes="2026-12-09"),
            "tipo de día desconocido": lambda p: next(iter(p["dias"].values())).update(t="inventado"),
            "semana sin número": lambda p: p["semanas"][1].update(n=7),
            "faltan secciones": lambda p: p.pop("dias"),
            "hueco desconocido": lambda p: p["textos"]["frases"].update(x="{inventado}"),
        }
        for nombre, rompe in casos.items():
            with self.subTest(nombre):
                p = copy.deepcopy(PLAN)
                rompe(p)
                codigo, lineas = por_comprobar(p)
                r = validar(p)
                self.assertTrue(r.errores, nombre)
                self.assertEqual(codigo, 1)
                esperadas = [f"AVISO  {a}" for a in r.avisos] + [f"ERROR  {e}" for e in r.errores]
                self.assertEqual(lineas, esperadas)
                self.assertFalse(training_plan.es_valido(p))

    def test_comprobar_py_ya_no_define_la_validacion(self):
        texto = (RAIZ / "comprobar.py").read_text(encoding="utf-8")
        for nombre in ("def _textos", "def _articulos", "def _objetivo_y_bloques", "VARIANTES_FV ="):
            self.assertNotIn(nombre, texto)
        self.assertNotIn("import comprobar", (RAIZ / "backend/app/repositories/training_plan.py").read_text(encoding="utf-8"))

    def test_el_repositorio_ya_no_toca_la_ruta_de_importacion(self):
        self.assertNotIn("sys.path", (RAIZ / "backend/app/repositories/training_plan.py").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
