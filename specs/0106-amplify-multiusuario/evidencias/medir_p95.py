"""T047: p95 de lectura en caliente con 3 cuentas sintéticas a la vez (spec 0106). DATOS INVENTADOS.

Levanta el PostgreSQL desechable de las pruebas, crea tres cuentas ordinarias con una nota y un peso cada una y lanza,
desde tres hilos a la vez, lecturas de /estado, /vistas, /notas y /peso por la misma entrada de Lambda (contrato v2,
rol de ejecución, RLS y conjunto de conexiones). Imprime el p95 por ruta y en total; no mide AWS ni la red.
    PG_BIN=... python specs/0106-amplify-multiusuario/evidencias/medir_p95.py
"""
import statistics
import sys
import threading
import time
import unittest
from pathlib import Path

raiz = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(raiz), str(raiz / "backend")]

from backend.tests.integration.test_aislamiento_multiusuario import Aislamiento  # noqa: E402

RUTAS = ("/api/v1/estado", "/api/v1/vistas", "/api/v1/notas", "/api/v1/peso")


class Medir(Aislamiento):
    def test_p95(self):
        for quien in ("A", "B"):
            self.pedir(quien, "POST", "/api/v1/notas", {"fecha": "2026-12-01", "texto": f"Nota de {quien}"})
            self.pedir(quien, "PUT", "/api/v1/cuenta/privacidad",
                       {"finalidad": "salud", "aceptada": True, "version_aviso": "v1"})
            self.pedir(quien, "PUT", "/api/v1/peso/2026-12-01", {"kg": 70.0})
        for quien in ("A", "B", "P"):  # en caliente
            for ruta in RUTAS:
                self.pedir(quien, "GET", ruta)
        tiempos = {r: [] for r in RUTAS}
        cerrojo = threading.Lock()

        def leer(quien):
            for _ in range(25):
                for ruta in RUTAS:
                    t = time.perf_counter()
                    estado = self.pedir(quien, "GET", ruta)[0]
                    d = time.perf_counter() - t
                    with cerrojo:
                        tiempos[ruta].append(d if estado in (200, 404) else float("inf"))

        hilos = [threading.Thread(target=leer, args=(q,)) for q in ("A", "B", "P")]
        for h in hilos:
            h.start()
        for h in hilos:
            h.join()
        todos = sorted(t for v in tiempos.values() for t in v)
        p95 = lambda v: sorted(v)[int(len(v) * 0.95) - 1]  # noqa: E731
        for ruta, v in tiempos.items():
            print(f"{ruta}: n={len(v)} mediana={statistics.median(v) * 1000:.1f} ms p95={p95(v) * 1000:.1f} ms")
        print(f"total: n={len(todos)} p95={p95(todos) * 1000:.1f} ms")
        self.assertLess(p95(todos), 3.0)


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0], "Medir.test_p95"], verbosity=1)
