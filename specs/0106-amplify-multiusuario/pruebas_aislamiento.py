"""Puerta de CI. Un PostgreSQL ausente nunca equivale a aislamiento comprobado."""
import sys
import unittest
from pathlib import Path

raiz = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(raiz), str(raiz / "backend")]


def main():
    modulos = {"test_rls_multiusuario", "test_entradas_multiusuario", "test_plan_sesiones", "test_repositories"}
    for patron in ("test_*0106*.py", "test_*multiusuario*.py"):
        modulos.update(p.stem for p in (raiz / "backend/tests/integration").glob(patron))
    pruebas = unittest.TestSuite()
    for nombre in sorted(modulos):
        suite = unittest.defaultTestLoader.loadTestsFromName("backend.tests.integration." + nombre)
        if not suite.countTestCases():
            raise SystemExit("Sin casos obligatorios en " + nombre)
        pruebas.addTests(suite)
    resultado = unittest.TextTestRunner().run(pruebas)
    return int(not resultado.wasSuccessful() or bool(resultado.skipped))


if __name__ == "__main__":
    sys.exit(main())
