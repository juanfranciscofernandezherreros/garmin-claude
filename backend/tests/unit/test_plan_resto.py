"""T015: qué hacer, tarjeta de Hoy, semanas, cumplimiento y coherencia dan lo mismo que ui/plan.js
(casos_plan_resto.json, capturados con Node antes del traslado)."""
import json
import unittest
from pathlib import Path

from app.domain.calculations import coherencia as co
from app.domain.calculations import plan_pasos as pp
from app.domain.calculations import plan_semana as ps
from app.domain.calculations.plan_diario import dia_plan

CASOS = json.loads((Path(__file__).resolve().parents[1] / "golden" / "casos_plan_resto.json").read_text(encoding="utf-8"))
PL, D = CASOS["plan"], CASOS["D"]
M = dia_plan(PL["weeks"], PL["races"], PL["dias"])


class PasosTest(unittest.TestCase):
    def test_cada_tipo_de_sesion(self):
        for caso in CASOS["pasos"]:
            with self.subTest(p=caso["p"], semana=caso["wk"]["n"]):
                self.assertEqual(pp.pasos(PL, caso["p"], caso["wk"]), caso["salida"])

    def test_huecos_del_calendario(self):
        wk = dict(PL["weeks"][2], n=9)
        for caso in CASOS["huecos"]:
            with self.subTest(fecha=caso["fecha"]):
                self.assertEqual(pp.huecos_del_calendario(caso["fecha"], M), caso["huecos"])
                self.assertEqual(pp.pasos(PL, {"t": "rest", "label": "Descanso"}, wk, caso["fecha"]), caso["salida"])


class HoyTest(unittest.TestCase):
    def test_tarjeta(self):
        for caso in CASOS["tarjeta"]:
            with self.subTest(hoy=caso["hoy"]):
                hechas = ps.hechas_del_dia(D, caso["hoy"])
                self.assertEqual(ps.tarjeta_hoy(D, caso["hoy"], M), caso["salida"])
                self.assertEqual(hechas, caso["hechas"])
                self.assertEqual([ps.texto_hecha(r) for r in hechas], caso["textos"])
                self.assertEqual(ps.sesion_hecha(M.get(caso["hoy"]), hechas), caso["hecha"])


class SemanasTest(unittest.TestCase):
    def test_semana_actual_y_bloques(self):
        for caso in CASOS["semanas"]:
            hoy = caso["hoy"]
            with self.subTest(hoy=hoy):
                self.assertEqual(ps.semana_actual(PL, hoy), caso["salida"])
                self.assertEqual(ps.bloque_de(PL, hoy), caso["macro"])
                self.assertEqual(ps.subtitulo_fase(PL, hoy, PL["weeks"][0]), caso["subtitulo"])
                self.assertEqual(ps.subtitulo_fase(PL, hoy, None), caso["sinSemana"])
                self.assertEqual(ps.dia_mes(hoy), caso["diaMes"])

    def test_km_etiquetas_y_textos(self):
        for caso in CASOS["km"]:
            with self.subTest(lunes=caso["lunes"]):
                self.assertEqual(ps.km_plan_semana(PL, caso["lunes"], M), caso["salida"])
        self.assertEqual([ps.etiqueta_semana(w) for w in PL["weeks"]], CASOS["etiquetas"])
        self.assertEqual(ps.textos_plan(PL), CASOS["textos"])

    def test_club_y_km_a_km(self):
        for caso in CASOS["sesiones"]:
            with self.subTest(p=caso["p"]):
                self.assertEqual(ps.es_club(caso["p"]), caso["club"])
                if caso["p"]:
                    self.assertEqual(ps.km_a_km(caso["p"]), caso["kmAKm"])

    def test_cumplimiento_y_carreras(self):
        for caso in CASOS["cumplimiento"]:
            with self.subTest(hoy=caso["hoy"]):
                self.assertEqual(ps.cumplimiento(PL, D, caso["hoy"]), caso["salida"])
        self.assertEqual(ps.carreras_por_dia(D), CASOS["carreras"])


class CoherenciaTest(unittest.TestCase):
    def test_mismas_contradicciones(self):
        for variante in CASOS["coherencia"]:
            for caso in variante["salida"]:
                with self.subTest(variante=variante["nombre"], hoy=caso["hoy"]):
                    self.assertEqual(co.coherencia(variante["PL"], caso["hoy"]), caso["errores"])


if __name__ == "__main__":
    unittest.main()
