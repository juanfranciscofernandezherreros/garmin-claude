"""Regresión de roles independiente de servicios externos."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import comprobar


class Independencia(unittest.TestCase):
    def test_decisiones(self):
        for autores, auditor, tercero, valido in [
            ("Codex", "Claude Code", "", True),
            ("Claude Code", "Codex", "", True),
            ("Codex", "codex", "", False),
            ("Claude Code", "Claude", "", False),
            ("Codex, Claude Code", "Codex", "", False),
            ("Codex, Claude Code", "Claude Code", "", False),
            ("Codex, Claude Code", "Revisor", "", False),
            ("Codex, Claude Code", "Revisor", "Revisor", True),
            ("Codex, Claude Code", "Codex", "Codex", False),
            ("Codex, Claude Code", "Claude", "Claude", False),
            ("", "Codex", "", False),
            ("otro", "Codex", "", False),
        ]:
            with self.subTest(autores=autores, auditor=auditor, tercero=tercero):
                campos = {"implementadores del candidato": autores, "auditor": auditor}
                entrega = {"implementadores del candidato": autores, "tercer auditor autorizado": tercero}
                self.assertEqual(comprobar._independiente_0106(campos, entrega), valido)

    def test_ausencia_y_discrepancia(self):
        campos = {"implementadores del candidato": "Codex", "auditor": "Claude Code"}
        for entrega in ({}, {"implementadores del candidato": "Claude Code"}):
            self.assertFalse(comprobar._independiente_0106(campos, entrega))
        self.assertFalse(comprobar._independiente_0106({"auditor": "Codex"}, campos))


if __name__ == "__main__":
    unittest.main()
