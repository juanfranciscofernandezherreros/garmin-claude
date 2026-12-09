"""Spec 0095 (T023): la guarda de lo retirado detecta los términos y las rutas antiguas y no prohíbe lo legítimo."""
import contextlib
import io
import unittest

import comprobar


class RetiradoTest(unittest.TestCase):
    def test_detecta_lo_retirado(self):
        for texto in ("npm run build:offline", "cordova platform add", "Connect IQ", "connectiq/manifest.xml",
                      "python generar_dashboard.py", "node ui/exportar_app.js", "Monkey C", "apk/compilar.ps1"):
            with self.subTest(texto=texto):
                self.assertIsNotNone(comprobar.TERMINOS_RETIRADOS.search(texto))

    def test_no_prohibe_lo_legitimo(self):
        # Garmin Connect (garminconnect), Java, Kotlin, Gradle o Capacitor de una futura spec no son lo retirado
        for texto in ("import garminconnect", "Garmin Connect", "plugins { kotlin(\"android\") }", "gradle wrapper",
                      "Capacitor", "build.gradle", "npm run build"):
            with self.subTest(texto=texto):
                self.assertIsNone(comprobar.TERMINOS_RETIRADOS.search(texto))

    def test_el_repositorio_esta_limpio(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(comprobar.retirado(), 0)

    def test_las_rutas_retiradas_no_estan_versionadas(self):
        versionados = comprobar._git(comprobar.ROOT, "ls-files").splitlines()
        self.assertEqual([f for f in versionados if f.startswith(comprobar.RUTAS_RETIRADAS)
                          and not f.startswith(comprobar.EXENTOS_RETIRADO)], [])


if __name__ == "__main__":
    unittest.main()
