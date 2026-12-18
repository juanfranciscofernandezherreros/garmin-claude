"""Arranque y cierre del frontend y el backend (specs 0089 y 0091). Con procesos falsos: sin puertos ni base.

  .\\.venv\\Scripts\\python.exe -m unittest discover -s frontend/tests
"""
import contextlib
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from app.cli import servidor_local  # noqa: E402


class Proceso:
    def __init__(self, orden):
        self.orden, self.terminado, self.corte = orden, False, True

    def wait(self):
        if self.corte and not self.terminado:
            self.corte = False
            raise KeyboardInterrupt
        return 0

    def poll(self):
        return 0 if self.terminado else None

    def terminate(self):
        self.terminado = True


def arrancar(**cambios):
    hechos = {"procesos": [], "abierto": []}

    def lanzar(orden, **_):
        hechos["procesos"].append(Proceso(orden))
        return hechos["procesos"][-1]

    piezas = {"lanzar": lanzar, "ocupado": lambda _: False, "preparar": lambda: True,
              "navegador": hechos["abierto"].append, "esperar": lambda *_: True,
              "liberar": lambda: None, "dormir": lambda _: None, **cambios}
    with contextlib.redirect_stdout(io.StringIO()):
        hechos["codigo"] = servidor_local.abrir(True, **piezas)
    return hechos


class LanzadorTest(unittest.TestCase):
    def test_al_cerrar_se_cierran_los_dos(self):
        h = arrancar()
        self.assertEqual((h["codigo"], len(h["procesos"])), (0, 2))
        self.assertTrue(all(p.terminado for p in h["procesos"]))
        self.assertEqual(h["abierto"], ["http://127.0.0.1:5180/"])

    def test_los_dos_solo_escuchan_en_este_ordenador(self):
        web, api = (p.orden for p in arrancar()["procesos"])
        self.assertEqual(api[api.index("--host") + 1], "127.0.0.1")
        self.assertEqual(api[api.index("--port") + 1], "5182")
        self.assertIn("5180", web)  # serve.py solo abre en 127.0.0.1

    def test_con_un_puerto_ocupado_no_arranca_nada(self):
        h = arrancar(ocupado=lambda p: p == 5182)
        self.assertEqual((h["codigo"], h["procesos"], h["abierto"]), (1, [], []))

    def test_el_navegador_se_abre_cuando_los_puertos_ya_escuchan(self):
        orden = []
        h = arrancar(esperar=lambda *_: orden.append("espera") or True, navegador=lambda u: orden.append("abre"))
        self.assertEqual((h["codigo"], orden), (0, ["espera", "abre"]))

    def test_si_un_proceso_muere_al_arrancar_no_se_abre_el_navegador_y_se_cierra_el_otro(self):
        def muere(procesos, *_):
            procesos[-1].terminado = True
            return False
        h = arrancar(esperar=muere)
        self.assertEqual((h["codigo"], h["abierto"]), (1, []))
        self.assertTrue(all(p.terminado for p in h["procesos"]))

    def test_esperar_listo(self):
        vivo, muerto = Proceso(["a"]), Proceso(["b"])
        muerto.terminado = True
        t = [0.0]
        dormir = lambda s: t.__setitem__(0, t[0] + s)  # noqa: E731
        reloj = lambda: t[0]  # noqa: E731
        self.assertTrue(servidor_local.esperar_listo([vivo], lambda _: True, 5, dormir, reloj))
        self.assertFalse(servidor_local.esperar_listo([muerto], lambda _: True, 5, dormir, reloj))
        self.assertFalse(servidor_local.esperar_listo([vivo], lambda _: False, 1, dormir, reloj))  # pasa el límite
        puertos = []
        self.assertTrue(servidor_local.esperar_listo([vivo], lambda p: puertos.append(p) or p in (5180, 5182) and len(puertos) > 3,
                                                     5, dormir, reloj))

    def test_si_ya_esta_abierto_cierra_el_dashboard_y_arranca_otro(self):
        cerrado = []
        h = arrancar(ocupado=lambda _: not cerrado, liberar=lambda: cerrado.append(True))
        self.assertEqual(cerrado, [True])
        self.assertEqual((h["codigo"], len(h["procesos"])), (0, 2))
        self.assertTrue(all(p.terminado for p in h["procesos"]))
        self.assertEqual(len(h["abierto"]), 1)

    def test_si_el_puerto_sigue_ocupado_no_arranca_nada(self):
        h = arrancar(ocupado=lambda _: True)
        self.assertEqual((h["codigo"], h["procesos"], h["abierto"]), (1, [], []))


if __name__ == "__main__":
    unittest.main()
