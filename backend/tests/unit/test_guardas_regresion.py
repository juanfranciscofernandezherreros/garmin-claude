"""Spec 0096, P7-B y P4-B: guardas deterministas de regresión y propiedades con semilla fija. Sin red, sin tiempos absolutos."""
import ast
import copy
import random
import re
import unittest
from pathlib import Path

from app.domain import plan_validacion
from app.repositories import plan_codigo
from backend.tests.golden import referencia
from backend.tests.performance.auditoria import servicios

RAIZ = Path(__file__).resolve().parents[3]
AUDITORIA = RAIZ / "backend" / "tests" / "performance" / "auditoria"
CI = (RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
RED = {"requests", "httpx", "http.client", "aiohttp", "ftplib", "smtplib"}


class GuardasDeCITest(unittest.TestCase):
    def test_el_check_conserva_su_nombre_estable(self):
        self.assertRegex(CI, r"(?m)^name: CI$")
        self.assertRegex(CI, r"(?m)^    name: calidad obligatoria$")

    def test_permisos_minimos_y_sin_secretos(self):
        self.assertRegex(CI, r"(?m)^permissions:\n  contents: read$")
        self.assertNotIn("secrets.", CI)
        self.assertNotIn("pull_request_target", CI)
        self.assertIn("persist-credentials: false", CI)

    def test_las_acciones_y_las_dependencias_estan_fijadas(self):
        for uso in re.findall(r"uses: (\S+)", CI):
            self.assertRegex(uso, r"@v\d+$", uso)
        self.assertIn("-r ci/requirements.txt", CI)
        self.assertIn("npm ci", CI)


class SinAccesosRealesTest(unittest.TestCase):
    def test_las_mediciones_no_importan_clientes_de_red(self):
        for f in AUDITORIA.glob("*.py"):
            arbol = ast.parse(f.read_text(encoding="utf-8"))
            for n in ast.walk(arbol):
                nombres = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or ""] if isinstance(n, ast.ImportFrom) else []
                for nombre in nombres:
                    self.assertNotIn(nombre, RED, f"{f.name} importa {nombre}")

    def test_las_peticiones_de_medicion_solo_van_al_equipo(self):
        for url in ("https://connect.garmin.com/", "http://192.168.1.5:5182/", "http://example.com/"):
            with self.subTest(url):
                with self.assertRaises(ValueError):
                    servicios.pedir(url)


class PropiedadesDelPlanTest(unittest.TestCase):
    """Con una semilla fija: ninguna corrupción del plan hace fallar al validador, y siempre devuelve errores en texto."""

    def test_un_plan_roto_se_informa_no_se_rompe(self):
        ref = plan_codigo.leer()
        base = referencia.plan_sintetico()
        azar = random.Random(96)
        valores = [None, 0, -1, 1.5, "", "x", "2026-02-30", [], {}, [1, 2], True]
        for _ in range(300):
            p = copy.deepcopy(base)
            for _ in range(azar.randint(1, 4)):
                seccion = azar.choice(list(p))
                destino = p[seccion]
                if isinstance(destino, list) and destino:
                    i = azar.randrange(len(destino))
                    destino[i] = azar.choice(valores) if not isinstance(destino[i], dict) or azar.random() < .3 else \
                        {**destino[i], azar.choice(list(destino[i]) or ["x"]): azar.choice(valores)}
                elif isinstance(destino, dict) and destino:
                    destino[azar.choice(list(destino))] = azar.choice(valores)
            try:
                r = plan_validacion.validar(p, ref.tipos, ref.ts, ref.tf, ref.origen)
            except (AttributeError, TypeError, KeyError, ValueError) as e:  # un fallo de robustez, no un error de formato
                self.fail(f"el validador se rompe con {type(e).__name__}: {e}")
            self.assertTrue(all(isinstance(e, str) for e in r.errores + r.avisos))

    def test_validar_es_determinista_y_no_modifica_el_plan(self):
        ref = plan_codigo.leer()
        p = referencia.plan_sintetico()
        antes = copy.deepcopy(p)
        a = plan_validacion.validar(p, ref.tipos, ref.ts, ref.tf, ref.origen)
        b = plan_validacion.validar(p, ref.tipos, ref.ts, ref.tf, ref.origen)
        self.assertEqual(a, b)
        self.assertEqual(p, antes)


if __name__ == "__main__":
    unittest.main()
