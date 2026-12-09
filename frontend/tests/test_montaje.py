"""El montaje de la web de React (spec 0093). Sin npm ni red: la compilación se simula.

  .\\.venv\\Scripts\\python.exe -m unittest discover -s frontend/tests
"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import montaje  # noqa: E402


class MontajeTest(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name)
        (self.raiz / "src").mkdir()
        (self.raiz / "src" / "main.tsx").write_text("uno", encoding="utf-8")
        (self.raiz / "package-lock.json").write_text("{}", encoding="utf-8")
        self.ordenes = []

    def npm(self, args, raiz):
        self.ordenes.append(args[0] if args[0] == "ci" else args[1])
        if args[0] == "ci":
            (raiz / "node_modules").mkdir(exist_ok=True)
            (raiz / "node_modules" / ".package-lock.json").write_text("{}", encoding="utf-8")
        else:
            (raiz / montaje.SALIDAS[args[1]]).mkdir(exist_ok=True)

    def test_solo_compila_cuando_cambia_el_codigo(self):
        for _ in range(2):
            montaje.asegurar("build", self.raiz, self.npm)
        self.assertEqual(self.ordenes, ["ci", "build"])
        (self.raiz / "src" / "main.tsx").write_text("dos", encoding="utf-8")
        montaje.asegurar("build", self.raiz, self.npm)
        self.assertEqual(self.ordenes, ["ci", "build", "build"])

    def test_una_compilacion_fallida_no_queda_como_buena(self):
        def roto(*_):
            raise montaje.ErrorMontaje("ha fallado")

        for _ in range(2):
            with self.assertRaises(montaje.ErrorMontaje):
                montaje.asegurar("build", self.raiz, roto)

    def compilado(self):
        carpeta = self.raiz / "dist-react"
        carpeta.mkdir()
        (carpeta / "index.html").write_text(
            '<head><script type="module" src="./assets/a.js"></script></head>', encoding="utf-8")
        (carpeta / montaje.HUELLA).write_text("x", encoding="utf-8")
        return carpeta

    def test_la_web_conectada_carga_su_configuracion_antes(self):
        destino = self.raiz / "dist"
        destino.mkdir()
        (destino / "pagina.js").write_text("de la web anterior", encoding="utf-8")
        montaje.construir_dist(destino, "http://127.0.0.1:5999", self.compilado())
        html = (destino / "index.html").read_text(encoding="utf-8")
        self.assertLess(html.index("config.js"), html.index('type="module"'))
        self.assertIn('"http://127.0.0.1:5999"', (destino / "config.js").read_text(encoding="utf-8"))
        self.assertEqual(sorted(p.name for p in destino.iterdir()), ["config.js", "index.html"])

    def test_la_api_solo_puede_estar_en_este_ordenador(self):
        for origen in ("http://ejemplo.com", "https://127.0.0.1:5182", "http://127.0.0.1:5182/otra"):
            with self.subTest(origen=origen), self.assertRaises(montaje.ErrorMontaje):
                montaje.construir_dist(self.raiz / "dist", origen, self.raiz)


if __name__ == "__main__":
    unittest.main()
