"""P10 (T045-T047): el detector de navegador del servidor de fixtures ya no depende de comprobar.py."""
import importlib.util
import unittest

from backend.tests.performance.auditoria import RAIZ

RUTA = RAIZ / "frontend" / "tests" / "lib" / "servidor_fixtures.py"
_spec = importlib.util.spec_from_file_location("servidor_fixtures", RUTA)
servidor = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(servidor)


class DetectorTest(unittest.TestCase):
    def test_no_usa_la_referencia_retirada(self):
        self.assertNotIn("import comprobar", RUTA.read_text(encoding="utf-8"))

    def test_ruta_fijada_que_existe(self):
        self.assertEqual(servidor.buscar_navegador({"COMPROBAR_NAVEGADOR": "x.exe"}, existe=lambda r: True), "x.exe")

    def test_ruta_fijada_que_no_existe_es_ninguno(self):
        self.assertIsNone(servidor.buscar_navegador({"COMPROBAR_NAVEGADOR": "x.exe"}, existe=lambda r: False))

    def test_ninguno_fuerza_la_ausencia(self):
        self.assertIsNone(servidor.buscar_navegador({"COMPROBAR_NAVEGADOR": "ninguno"}, existe=lambda r: True))

    def test_rutas_conocidas_antes_que_el_path(self):
        r = servidor.buscar_navegador({}, existe=lambda r: r.endswith("chrome.exe"), cual=lambda n: "otro")
        self.assertTrue(r.endswith("chrome.exe"))

    def test_por_el_path(self):
        r = servidor.buscar_navegador({}, existe=lambda r: False, cual=lambda n: "/bin/chromium" if n == "chromium" else None)
        self.assertEqual(r, "/bin/chromium")

    def test_sin_navegador(self):
        self.assertIsNone(servidor.buscar_navegador({}, existe=lambda r: False, cual=lambda n: None))


if __name__ == "__main__":
    unittest.main()
