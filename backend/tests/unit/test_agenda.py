"""T015: la Agenda del dominio da lo mismo que ui/agenda.js (casos_agenda.json, capturados con Node y un plan
y salud sintéticos en 2026)."""
import json
import unittest
from pathlib import Path

from app.domain.calculations import agenda as ag
from app.domain.calculations.plan_diario import dia_plan

CASOS = json.loads((Path(__file__).resolve().parents[1] / "golden" / "casos_agenda.json").read_text(encoding="utf-8"))
E = CASOS["entrada"]
M = dia_plan(E["weeks"], E["races"], E["dias"])


class AgendaTest(unittest.TestCase):
    def test_datos_de_la_agenda(self):
        for caso in CASOS["agendaDatos"]:
            with self.subTest(hoy=caso["hoy"]):
                obtenido = ag.agenda_datos(7, caso["hoy"], E["D"], E["health"], E["stats"], M)
                self.assertEqual(obtenido, caso["salida"])

    def test_semana(self):
        for caso in CASOS["agendaSemana"]:
            with self.subTest(w=caso["w"]):
                self.assertEqual(ag.agenda_semana(caso["w"], M, E["D"], E["weeks"]), caso["salida"])

    def test_fechas_y_lineas(self):
        for k in E["fechas"]:
            with self.subTest(k=k):
                self.assertEqual(ag.dia_largo(k), CASOS["diaLargo"][k])
                self.assertEqual(ag.dia_corto(k), CASOS["diaCorto"][k])
                self.assertEqual(ag.salud_dia(next((h for h in E["health"] if h["fecha"] == k), None),
                                              next((s for s in E["stats"] if s["fecha"] == k), None)),
                                 CASOS["saludDia"][k])
        for r, esperado in zip(E["D"], CASOS["lineaActividad"]):
            with self.subTest(actividad=r.get("activityName")):
                self.assertEqual(ag.linea_actividad(r), esperado)


if __name__ == "__main__":
    unittest.main()
