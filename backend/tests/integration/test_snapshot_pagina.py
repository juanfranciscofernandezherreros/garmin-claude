"""Spec 0093 (T046): la página lleva dentro lo mismo que responde la API, con DATOS INVENTADOS."""
import json
import unittest
from datetime import datetime
from unittest import mock

from app.cli import generar_dashboard
from app.domain.errors import ErrorDashboard
from app.schemas.dashboard import DashboardResponse
from app.schemas.vistas import VistasResponse
from app.services import vistas_service
from backend.tests.integration import entradas_sinteticas


class SnapshotPaginaTest(unittest.TestCase):
    def setUp(self):
        D, X, PL = entradas_sinteticas.entradas()
        self.datos = {"D": D, "X": X, "PL": PL, "momento": datetime.now().replace(microsecond=0)}

    def test_cumple_los_contratos_de_la_api(self):
        s = generar_dashboard.snapshot(self.datos)
        self.assertEqual(list(s), ["dashboard", "vistas"])
        d = DashboardResponse.model_validate(s["dashboard"])
        VistasResponse.model_validate(s["vistas"])
        momento = datetime.fromisoformat(s["dashboard"]["generated_at"])
        self.assertEqual(s["vistas"], vistas_service.componer(d.data, d.details, d.plan, momento))
        json.dumps(s, allow_nan=False)  # el navegador no lee NaN

    def test_un_fallo_del_montaje_no_ensena_datos(self):
        fallo = mock.Mock(returncode=1, stderr="Traceback con un dato 71,3\nmontaje: falta Node.js (npm)\n", stdout="")
        with mock.patch.object(generar_dashboard.subprocess, "run", return_value=fallo):
            with self.assertRaises(ErrorDashboard) as e:
                generar_dashboard.pagina(self.datos)
        self.assertIn("falta Node.js", str(e.exception))
        self.assertNotIn("71,3", str(e.exception))


if __name__ == "__main__":
    unittest.main()
