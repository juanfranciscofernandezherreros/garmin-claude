"""Spec 0093 (T048): qué hacen los .bat, ejecutados en una carpeta temporal con órdenes de mentira.

Solo Windows. Ni Garmin ni la base: cada orden se limita a apuntar su nombre.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ORDENES = ("garmin_sync", "garmin_details", "servidor_local")


@unittest.skipUnless(sys.platform == "win32", "los .bat son de Windows")
class LanzadoresTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temporal = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporal.cleanup)
        cls.carpeta = Path(temporal.name) / "proyecto con espacios"
        venv.create(cls.carpeta / ".venv", with_pip=False)
        for bat in ROOT.glob("*.bat"):
            shutil.copy(bat, cls.carpeta / bat.name)
        for nombre in ORDENES:
            guion = cls.carpeta / "backend" / "app" / "cli" / f"{nombre}.py"
            guion.parent.mkdir(parents=True, exist_ok=True)
            guion.write_text(
                "import os, sys\nfrom pathlib import Path\n"
                f"open('hecho.txt', 'a').write(' '.join(['{nombre}', *sys.argv[1:]]) + '\\n')\n"
                f"sys.exit(1 if os.environ.get('FALLA') == '{nombre}' else 0)\n", encoding="utf-8")
        # Compiladores y generador retirados (spec 0095): si algún lanzador los llamara, quedaría apuntado
        for app in ("apk", "android", "connectiq"):
            (cls.carpeta / app).mkdir()
            (cls.carpeta / app / "compilar.ps1").write_text(f"Add-Content hecho.txt '{app}'\n", encoding="utf-8")
        (cls.carpeta / "backend" / "app" / "cli" / "generar_dashboard.py").write_text(
            "open('hecho.txt', 'a').write('generar_dashboard\\n')\n", encoding="utf-8")

    def ejecutar(self, bat, falla=""):
        registro = self.carpeta / "hecho.txt"
        registro.unlink(missing_ok=True)
        r = subprocess.run(["cmd", "/c", str(self.carpeta / bat)], cwd=self.carpeta.parent, capture_output=True,
                           stdin=subprocess.DEVNULL, env={**os.environ, "FALLA": falla}, timeout=120)
        return r.returncode, registro.read_text(encoding="utf-8-sig", errors="replace").split("\n")[:-1]

    def test_abrir_arranca_el_programa_local(self):
        codigo, hecho = self.ejecutar("Abrir dashboard.bat")
        self.assertEqual((codigo, hecho), (0, ["servidor_local --abrir"]))

    def test_actualizar_solo_sincroniza_y_se_para_en_el_primer_fallo(self):
        codigo, hecho = self.ejecutar("Actualizar dashboard.bat")
        self.assertEqual((codigo, hecho), (0, ["garmin_sync", "garmin_details"]))
        codigo, hecho = self.ejecutar("Actualizar dashboard.bat", falla="garmin_sync")
        self.assertEqual((codigo, hecho), (1, ["garmin_sync"]))
        codigo, hecho = self.ejecutar("Actualizar dashboard.bat", falla="garmin_details")
        self.assertEqual((codigo, hecho), (1, ["garmin_sync", "garmin_details"]))

    def test_sin_ventana_solo_sincroniza(self):
        _, hecho = self.ejecutar("run_sync.bat")
        self.assertEqual(hecho, ["garmin_sync", "garmin_details"])

    def test_ningun_lanzador_nombra_lo_retirado(self):
        """Spec 0095: ni generadores, ni compiladores de apps, ni empaquetadores."""
        retirado = ("generar_dashboard", "compilar.ps1", "apk", "android", "connectiq", "gradle", "cordova", "dashboard.html")
        for bat in ROOT.glob("*.bat"):
            codigo = "\n".join(l for l in bat.read_text(encoding="utf-8").lower().splitlines()
                               if not l.startswith("rem "))
            for palabra in retirado:
                self.assertNotIn(palabra, codigo, f"{bat.name}: {palabra}")


if __name__ == "__main__":
    unittest.main()
