"""Spec 0096, P1: agenda_semana con el índice por día da exactamente lo mismo que recorrer todas las actividades."""
import random
import unittest
from datetime import date, timedelta

from app.domain.calculations import agenda


def referencia(w, M, D, semanas):
    """La versión anterior, tal cual."""
    pw = next((x["km"] for x in semanas if x["lunes"] == w), None)
    if pw is None:
        pw = 0
        for i in range(7):
            p = M.get(agenda._sumar_dias(w, i))
            pw += (p.get("km") or 0) if p else 0
    ak = 0
    for i in range(7):
        k = agenda._sumar_dias(w, i)
        for r in D:
            if r["startTimeLocal"][:10] == k and agenda.run_js(r["type"]):
                ak += r["distance"] / 1000
    return [ak, pw]


class AgendaSemanaTest(unittest.TestCase):
    def test_mismo_resultado_que_recorrer_todas(self):
        azar = random.Random(96)
        base = date(2026, 1, 5)
        D = [{"startTimeLocal": f"{base + timedelta(days=azar.randrange(70))} 10:00:00",
              "type": azar.choice(["running", "cycling", "trail_running", "strength_training"]),
              "distance": azar.uniform(0, 30000)} for _ in range(400)]
        M = {str(base + timedelta(days=i)): {"km": azar.choice([0, 5, 10.5, None])} for i in range(70)}
        semanas = [{"lunes": str(base + timedelta(days=7 * i)), "km": 20 + i} for i in range(0, 10, 2)]
        por_dia = agenda.km_carrera_por_dia(D)
        for i in range(11):
            w = str(base + timedelta(days=7 * i))
            esperado = referencia(w, M, D, semanas)
            self.assertEqual(agenda.agenda_semana(w, M, D, semanas, por_dia), esperado)
            self.assertEqual(agenda.agenda_semana(w, M, D, semanas), esperado)


if __name__ == "__main__":
    unittest.main()
