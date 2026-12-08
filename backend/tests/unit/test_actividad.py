"""T015: la sección Actividad del dominio da lo mismo que ui/actividad.js (casos_actividad.json, capturados
con Node y el reloj fijado a 2026-12-08 12:00)."""
import json
import unittest
from pathlib import Path

from app.domain.calculations import actividad as ac

CASOS = json.loads((Path(__file__).resolve().parents[1] / "golden" / "casos_actividad.json").read_text(encoding="utf-8"))
D = CASOS["D"]
HOY = "2026-12-08"
NOMBRE = CASOS["nombresTipo"]


def nombre_tipo(t):
    return NOMBRE.get(t, t)


class ActividadTest(unittest.TestCase):
    def test_corte(self):
        for c in CASOS["corte"]:
            with self.subTest(dias=c["dias"]):
                self.assertEqual(ac.corte_periodo(c["dias"], HOY), c["salida"])

    def test_filtrar_y_tipos(self):
        for c in CASOS["filtrar"]:
            with self.subTest(**{"dias": c["dias"], "tipo": c["tipo"]}):
                self.assertEqual(ac.filtrar_actividades(D, c["dias"], c["tipo"], HOY), c["salida"])
        for c in CASOS["tipos"]:
            with self.subTest(dias=c["dias"]):
                self.assertEqual(ac.tipos_periodo(D, c["dias"], HOY), c["salida"])

    def test_totales(self):
        for c in CASOS["totales"]:
            with self.subTest(nombre=c["nombre"]):
                entrada = {"todas": D, "sinCarreras": [r for r in D if r["type"] != "running"], "vacio": []}[c["nombre"]]
                self.assertEqual(ac.totales_actividades(entrada), c["salida"])

    def test_volumen_tipo_calendario(self):
        for c in CASOS["volumen"]:
            with self.subTest(met=c["met"]):
                self.assertEqual(ac.volumen_semanal_act(D, c["met"]), c["salida"])
        for c in CASOS["porTipo"]:
            with self.subTest(nombre=c["nombre"]):
                self.assertEqual(ac.por_tipo_act(D if c["nombre"] == "todas" else []), c["salida"])
        for c in CASOS["calendario"]:
            with self.subTest(dias=c["dias"]):
                obtenido = ac.calendario_act(D, D, c["dias"], HOY)
                self.assertEqual({"desde": obtenido["desde"], "minutos": obtenido["minutos"]}, c["salida"])

    def test_opacidad_orden_busqueda_kpis_ritmo(self):
        for c in CASOS["opacidad"]:
            self.assertEqual(ac.opacidad_cal(c["m"]), c["salida"])
        for c in CASOS["orden"]:
            with self.subTest(orden=c["orden"]):
                self.assertEqual(ac.ordenar_actividades(D, c["orden"]), c["salida"])
        for c in CASOS["buscar"]:
            with self.subTest(q=c["q"]):
                self.assertEqual(ac.buscar_actividades(D, c["q"], nombre_tipo), c["salida"])
        for r, c in zip(D, CASOS["kpis"]):
            with self.subTest(nombre=c["nombre"]):
                self.assertEqual(ac.kpis_actividad(r), c["salida"])
        self.assertEqual(ac.ritmo_detalle([0.5, 2.1, 0.8, 3.0, None]), CASOS["ritmo"][0]["salida"])


if __name__ == "__main__":
    unittest.main()
