"""Specs 0093 y 0108: qué hacen los lanzadores, ejecutados en una carpeta temporal con órdenes de mentira.

Ni Garmin ni la base: cada orden se limita a apuntar su nombre. Se lanzan con el Python de quien ejecuta la prueba,
que no es el del .venv temporal: así se comprueba también que se vuelven a lanzar con el del .venv.
"""
import ast
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LANZADORES = ("lanzador.py", "abrir_dashboard.py", "actualizar_dashboard.py", "sincronizar.py")
ORDENES = ("garmin_sync", "garmin_details", "servidor_local")


class LanzadoresTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temporal = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporal.cleanup)
        cls.carpeta = Path(temporal.name) / "proyecto con espacios"
        venv.create(cls.carpeta / ".venv", with_pip=False)
        for nombre in LANZADORES:
            shutil.copy(ROOT / nombre, cls.carpeta / nombre)
        for nombre in ORDENES:
            guion = cls.carpeta / "backend" / "app" / "cli" / f"{nombre}.py"
            guion.parent.mkdir(parents=True, exist_ok=True)
            guion.write_text(
                "import os, sys\n"
                "en_venv = sys.prefix != sys.base_prefix\n"
                f"open('hecho.txt', 'a').write(' '.join(['{nombre}' + ('' if en_venv else '!sin-venv'), *sys.argv[1:]]) + '\\n')\n"
                f"print('salida de {nombre}')\n"
                f"sys.exit(1 if os.environ.get('FALLA') == '{nombre}' else 0)\n", encoding="utf-8")
        # Compiladores y generador retirados (spec 0095): si algún lanzador los llamara, quedaría apuntado
        (cls.carpeta / "backend" / "app" / "cli" / "generar_dashboard.py").write_text(
            "open('hecho.txt', 'a').write('generar_dashboard\\n')\n", encoding="utf-8")

    def ejecutar(self, lanzador, falla=""):
        for f in ("hecho.txt", "sync_output.log"):
            (self.carpeta / f).unlink(missing_ok=True)
        r = subprocess.run([sys.executable, str(self.carpeta / lanzador)], cwd=self.carpeta.parent,
                           capture_output=True, stdin=subprocess.DEVNULL, env={**os.environ, "FALLA": falla},
                           timeout=120)
        registro = self.carpeta / "hecho.txt"
        hecho = registro.read_text(encoding="utf-8").split("\n")[:-1] if registro.exists() else []
        return r.returncode, hecho

    def test_abrir_arranca_el_programa_local_con_el_python_del_venv(self):
        self.assertEqual(self.ejecutar("abrir_dashboard.py"), (0, ["servidor_local --abrir"]))

    def test_actualizar_solo_sincroniza_y_se_para_en_el_primer_fallo(self):
        self.assertEqual(self.ejecutar("actualizar_dashboard.py"), (0, ["garmin_sync", "garmin_details"]))
        self.assertEqual(self.ejecutar("actualizar_dashboard.py", falla="garmin_sync"), (1, ["garmin_sync"]))
        self.assertEqual(self.ejecutar("actualizar_dashboard.py", falla="garmin_details"),
                         (1, ["garmin_sync", "garmin_details"]))

    def test_sin_ventana_solo_sincroniza_y_escribe_en_sync_output(self):
        codigo, hecho = self.ejecutar("sincronizar.py")
        self.assertEqual((codigo, hecho), (0, ["garmin_sync", "garmin_details"]))
        texto = (self.carpeta / "sync_output.log").read_text(encoding="utf-8")
        self.assertIn("salida de garmin_sync", texto)
        self.assertIn("salida de garmin_details", texto)
        self.assertFalse((self.carpeta / "sync.log").exists())

    def test_sin_venv_lo_dice_y_no_ejecuta_nada(self):
        otra = self.carpeta.parent / "sin venv"
        otra.mkdir(exist_ok=True)
        for nombre in LANZADORES:
            shutil.copy(ROOT / nombre, otra / nombre)
        r = subprocess.run([sys.executable, str(otra / "sincronizar.py")], capture_output=True, text=True,
                           stdin=subprocess.DEVNULL, timeout=60)
        self.assertEqual(r.returncode, 1)
        self.assertIn(".venv", r.stdout)

    def test_ningun_lanzador_nombra_lo_retirado_ni_borra(self):
        """Spec 0095: ni generadores, ni compiladores de apps, ni empaquetadores; nunca --borrar-eliminadas."""
        retirado = ("generar_dashboard", "compilar.ps1", "apk", "android", "connectiq", "gradle", "cordova",
                    "dashboard.html", "--borrar-eliminadas", ".bat")
        for nombre in LANZADORES:
            arbol = ast.parse((ROOT / nombre).read_text(encoding="utf-8"))
            for nodo in ast.walk(arbol):  # sin docstrings ni comentarios: solo lo que se ejecuta
                cuerpo = getattr(nodo, "body", None)
                if isinstance(cuerpo, list) and cuerpo and isinstance(cuerpo[0], ast.Expr) \
                        and isinstance(getattr(cuerpo[0], "value", None), ast.Constant):
                    cuerpo.pop(0)
            codigo = ast.unparse(arbol).lower()
            for palabra in retirado:
                self.assertNotIn(palabra, codigo, f"{nombre}: {palabra}")

    def test_servidor_local_reconoce_el_proceso_del_lanzador(self):
        sys.path.insert(0, str(ROOT / "backend"))
        from app.cli import servidor_local
        procesos = [
            {"ProcessId": 10, "ParentProcessId": 1, "Name": "python.exe", "CommandLine": "python C:\\p\\abrir_dashboard.py"},
            {"ProcessId": 11, "ParentProcessId": 1, "Name": "python.exe", "CommandLine": "python otro_programa.py"},
            {"ProcessId": 12, "ParentProcessId": 1, "Name": "cmd.exe", "CommandLine": "cmd /c abrir_dashboard.py"},
        ]
        self.assertEqual(servidor_local.sobrantes(procesos, yo=99), [10])

    def test_no_quedan_bat_en_la_raiz(self):
        self.assertEqual(sorted(p.name for p in ROOT.glob("*.bat")), [])


if __name__ == "__main__":
    unittest.main()
