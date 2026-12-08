"""T012: comprobar.py topologia detecta capas que faltan y un frontend que toca datos."""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import comprobar


def _montar(raiz, capas=comprobar.CAPAS_BACKEND, js="fetch('/api/v1/dashboard')", ui=None):
    for capa in capas:
        (raiz / "backend" / "app" / capa).mkdir(parents=True)
    for nombre in ("pyproject.toml", "requirements.lock"):
        (raiz / "backend" / nombre).write_text("", encoding="utf-8")
    (raiz / "frontend" / "src").mkdir(parents=True)
    (raiz / "frontend" / "src" / "app.js").write_text(js, encoding="utf-8")
    (raiz / "ui").mkdir()
    for nombre, codigo in (ui or {}).items():
        (raiz / "ui" / f"{nombre}.js").write_text(codigo, encoding="utf-8")


class TopologiaTest(unittest.TestCase):
    def comprobar(self, **montaje):
        with tempfile.TemporaryDirectory() as d:
            _montar(Path(d), **montaje)
            salida = io.StringIO()
            with contextlib.redirect_stdout(salida):
                return comprobar.topologia(d), salida.getvalue()

    def test_estructura_correcta(self):
        self.assertEqual(self.comprobar()[0], 0)

    def test_falta_una_capa(self):
        codigo, salida = self.comprobar(capas=comprobar.CAPAS_BACKEND[1:])
        self.assertEqual(codigo, 1)
        self.assertIn("backend/app/api", salida)

    def test_frontend_que_toca_la_base(self):
        codigo, salida = self.comprobar(js="const u = 'postgresql://x';")
        self.assertEqual(codigo, 1)
        self.assertIn("frontend/src/app.js", salida)

    def test_frontend_que_llama_a_un_calculo_de_ui(self):
        codigo, salida = self.comprobar(js="const filas = cumplimientoDatos(hoy);",
                                        ui={"plan": "function cumplimientoDatos(hoy){}"})
        self.assertEqual(codigo, 1)
        self.assertIn("cumplimientoDatos()", salida)

    def test_frontend_que_incluye_un_fichero_con_calculos(self):
        codigo, salida = self.comprobar(js="/*__PLAN_JS__*/\n")
        self.assertEqual(codigo, 1)
        self.assertIn("ui/plan.js", salida)

    def test_comparar_en_el_navegador_solo_en_su_pagina(self):
        codigo, salida = self.comprobar(js="compararActividades(a, b)")
        self.assertEqual(codigo, 1)
        self.assertIn("pages/comparar.js", salida)

    def test_la_presentacion_propia_se_admite(self):
        self.assertEqual(self.comprobar(js="const diaLargo=k=>k;\ndiaLargo(hoy)",
                                        ui={"agenda": "function diaLargo(k){}"})[0], 0)

    def test_python_de_producto_en_la_raiz_o_base_remota(self):
        with tempfile.TemporaryDirectory() as carpeta:
            raiz = Path(carpeta)
            (raiz / "backend" / "app").mkdir(parents=True)
            (raiz / "otro_programa.py").write_text("", encoding="utf-8")
            (raiz / ".env.example").write_text("SUPABASE_DB_URL=x", encoding="utf-8")
            salida = io.StringIO()
            with contextlib.redirect_stdout(salida):
                self.assertEqual(comprobar.topologia(raiz), 1)
        self.assertIn("otro_programa.py está en la raíz", salida.getvalue())
        self.assertIn(".env.example nombra la base remota", salida.getvalue())


if __name__ == "__main__":
    unittest.main()
