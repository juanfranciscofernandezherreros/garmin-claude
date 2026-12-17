"""Spec 0106, T018: la lista positiva de la Lambda es la misma que la del BFF y cubre las operaciones de la API."""
import json
import shutil
import subprocess
import unittest
from pathlib import Path

from app.api import security
from app.main import app

RAIZ = Path(__file__).resolve().parents[3]


class ListaPositivaTest(unittest.TestCase):
    def test_igual_que_la_del_bff(self):
        node = shutil.which("node")
        self.assertIsNotNone(node, "hace falta Node para comparar con app/_lib/autorizacion.mjs")
        modulo = (RAIZ / "app" / "_lib" / "autorizacion.mjs").as_uri()
        r = subprocess.run([node, "--input-type=module", "-e",
                            f"import {{ OPERACIONES }} from '{modulo}'; console.log(JSON.stringify(OPERACIONES));"],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        bff = [(m, p, sorted(q)) for m, p, q in json.loads(r.stdout)]
        self.assertEqual(bff, [(m, p, sorted(q)) for m, p, q in security.OPERACIONES])

    def test_toda_operacion_de_la_api_tiene_decision(self):
        """Una ruta nueva de FastAPI sin decisión en la lista queda denegada; esta prueba obliga a decidirla."""
        documentadas = {(m.upper(), r) for r, ops in app.openapi()["paths"].items() for m in ops}
        solo_pc = {("POST", "/api/v1/plan-garmin/sincronizacion")}
        ejemplo = {"fecha": "2026-12-01", "comida_id": "1", "nota_id": "1", "seccion": "dias", "clave": "2026-12-01",
                   "idempotencyKey": "abc", "actividad_id": "1"}
        for metodo, ruta in sorted(documentadas - solo_pc):
            concreta = ruta.format(**ejemplo)
            with self.subTest(f"{metodo} {ruta}"):
                self.assertTrue(security.autorizar(metodo, concreta, "propietario"), concreta)
        for metodo, ruta in solo_pc:
            self.assertFalse(security.autorizar(metodo, ruta, "propietario"))
