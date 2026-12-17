"""T013: el esquema de /api/v1/dashboard acepta el fixture sintético y rechaza campos desconocidos."""
import json
import unittest
from pathlib import Path

from pydantic import ValidationError

from app.schemas.dashboard import DashboardResponse

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "dashboard.json"


def cargar():
    datos = json.loads(FIXTURE.read_text(encoding="utf-8"))
    return {k: v for k, v in datos.items() if not k.startswith("_")}


class DashboardSchemaTest(unittest.TestCase):
    def test_fixture_valido(self):
        r = DashboardResponse(**cargar())
        self.assertEqual(r.version, "fixture-1")
        self.assertEqual(set(r.model_dump()), {"version", "generated_at", "data", "details", "plan", "sync", "capabilities",
                                                  "estado_datos", "estado_plan"}) \
            if "generated_at" in cargar() else None

    def test_campo_extra_se_rechaza(self):
        with self.assertRaises(ValidationError):
            DashboardResponse(**{**cargar(), "generated_at": "2026-12-08T00:00:00Z", "user_id": "42"})


if __name__ == "__main__":
    unittest.main()
