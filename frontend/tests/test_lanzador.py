"""Arranque y cierre del frontend y el backend separados (spec 0089, T021). Con piezas falsas: sin puertos ni base.

  .\\.venv\\Scripts\\python.exe -m unittest discover -s frontend/tests
"""
import contextlib
import io
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import notas_local  # noqa: E402


class Api:
    def __init__(self, orden, cwd=None):
        self.orden, self.terminada, self.corte = orden, False, True

    def wait(self):
        if self.corte:
            self.corte = False
            raise KeyboardInterrupt
        return 0

    def poll(self):
        return 0 if self.terminada else None

    def terminate(self):
        self.terminada = True


class Estatico:
    def __init__(self, *_):
        self.cerrado = False

    def serve_forever(self):
        pass

    def shutdown(self):
        pass

    def server_close(self):
        self.cerrado = True


def arrancar(**cambios):
    hechos = {}

    def lanzar(orden, cwd=None):
        hechos["api"] = Api(orden, cwd)
        return hechos["api"]

    def servidor(puerto, carpeta):
        hechos["puerto"], hechos["web"] = puerto, Estatico()
        return hechos["web"]

    piezas = {"lanzar": lanzar, "servidor": servidor, "ocupado": lambda _: False,
              "montar": lambda origen_api=None: "dist", **cambios}
    with contextlib.redirect_stdout(io.StringIO()):
        hechos["codigo"] = notas_local.abrir_separado(False, **piezas)
    return hechos


class LanzadorTest(unittest.TestCase):
    def test_al_cerrar_se_cierran_los_dos(self):
        h = arrancar()
        self.assertEqual((h["codigo"], h["puerto"]), (0, 5180))
        self.assertTrue(h["api"].terminada)
        self.assertTrue(h["web"].cerrado)

    def test_la_api_solo_escucha_en_este_ordenador(self):
        orden = arrancar()["api"].orden
        self.assertEqual(orden[orden.index("--host") + 1], "127.0.0.1")
        self.assertEqual(orden[orden.index("--port") + 1], "5182")

    def test_con_un_puerto_ocupado_no_arranca_nada(self):
        h = arrancar(ocupado=lambda p: p == 5182)
        self.assertEqual(h["codigo"], 1)
        self.assertNotIn("api", h)

    def test_sin_la_variable_sigue_el_de_siempre(self):
        for valor, esperado in ((None, False), ("1", False), ("0", True)):
            with mock.patch.dict(os.environ, {} if valor is None else {"GARMIN_LEGACY_DASHBOARD": valor}, clear=False):
                if valor is None:
                    os.environ.pop("GARMIN_LEGACY_DASHBOARD", None)
                self.assertIs(notas_local.separado(), esperado)


if __name__ == "__main__":
    unittest.main()
