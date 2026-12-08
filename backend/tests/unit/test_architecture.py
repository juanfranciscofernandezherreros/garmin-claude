"""T011: dependencias entre capas (decisiones §3). Lee el código con ast; no importa nada."""
import ast
import unittest
from pathlib import Path

APP = Path(__file__).resolve().parents[2] / "app"
PROHIBIDO_EN_DOMINIO = {"fastapi", "starlette", "pg8000", "garminconnect", "plan_bd", "datos_bd",
                        "notas_local", "ui", "frontend", "apk", "android", "connectiq"}
PROHIBIDO_EN_TODO = {"ui", "frontend", "apk", "android", "connectiq"}
CAPAS = ("api", "services", "domain", "repositories", "integrations", "schemas", "config", "cli")


def importaciones(fichero):
    arbol = ast.parse(fichero.read_text(encoding="utf-8"))
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            for a in nodo.names:
                yield a.name
        elif isinstance(nodo, ast.ImportFrom) and nodo.module and nodo.level == 0:
            yield nodo.module


def ficheros(carpeta):
    return sorted(carpeta.rglob("*.py"))


def capa(fichero):
    partes = fichero.relative_to(APP).parts
    return partes[0] if len(partes) > 1 else None


class ArquitecturaTest(unittest.TestCase):
    def test_el_dominio_no_importa_tecnologia_ni_presentacion(self):
        for f in ficheros(APP / "domain"):
            for mod in importaciones(f):
                self.assertNotIn(mod.split(".")[0], PROHIBIDO_EN_DOMINIO, f"{f.name} importa {mod}")

    def test_el_backend_no_importa_presentacion_ni_apps(self):
        for f in ficheros(APP):
            for mod in importaciones(f):
                self.assertNotIn(mod.split(".")[0], PROHIBIDO_EN_TODO, f"{f.name} importa {mod}")

    def test_sin_ciclos_entre_modulos_de_app(self):
        grafo = {}
        for f in ficheros(APP):
            nombre = ".".join(f.relative_to(APP.parent).with_suffix("").parts)
            grafo[nombre] = [m for m in importaciones(f) if m.startswith("app.")]
        visto, pila = set(), set()

        def recorrer(n, camino):
            if n in pila:
                raise AssertionError("ciclo: " + " -> ".join(camino + [n]))
            if n in visto:
                return
            pila.add(n)
            for m in grafo.get(n, []):
                recorrer(m, camino + [n])
            pila.discard(n)
            visto.add(n)

        for n in grafo:
            recorrer(n, [])

    def test_capas_conocidas(self):
        for f in ficheros(APP):
            c = capa(f)
            self.assertTrue(c is None or c in CAPAS or c == "__init__", f"capa desconocida: {f}")


if __name__ == "__main__":
    unittest.main()
