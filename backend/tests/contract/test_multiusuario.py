"""Contrato aditivo de 0106 (T026): estados del panel, cuenta y borrador en el OpenAPI. Sin base ni red."""
import unittest

from app.main import app
from app.schemas.dashboard import DashboardResponse
from app.services import dashboard_service


class Contrato0106(unittest.TestCase):
    def test_respuesta_incompleta_con_la_forma_de_siempre(self):
        from datetime import datetime, timezone
        r = dashboard_service.respuesta_incompleta("sin_datos", "ausente", datetime(2026, 12, 17, tzinfo=timezone.utc))
        self.assertIsInstance(r, DashboardResponse)
        d = r.model_dump()
        self.assertEqual((d["data"], d["details"], d["plan"], d["sync"]["ultima"]), ([], {}, None, None))

    def test_rutas_nuevas_documentadas(self):
        rutas = app.openapi()["paths"]
        for ruta, metodos in {"/api/v1/cuenta": {"get", "patch"}, "/api/v1/cuenta/privacidad": {"put"},
                              "/api/v1/plan/borrador": {"get", "delete"},
                              "/api/v1/plan/borrador/publicar": {"post"}}.items():
            self.assertTrue(metodos <= set(rutas[ruta]), ruta)
        dash = app.openapi()["components"]["schemas"]["DashboardResponse"]["properties"]
        self.assertEqual(set(dash["estado_plan"]["enum"]), {"publicado", "ausente"})
        self.assertIn("404", rutas["/api/v1/plan"]["get"]["responses"])

    def test_nadie_manda_su_usuario_en_la_entrada(self):
        for nombre, esquema in app.openapi()["components"]["schemas"].items():
            with self.subTest(nombre):
                self.assertFalse({"user_id", "rol", "auth_subject"} & set(esquema.get("properties", {})))


if __name__ == "__main__":
    unittest.main()
