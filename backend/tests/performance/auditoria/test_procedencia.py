"""P27 (T049-T052): la procedencia de una medición: commit, medidor, árbol y comando, sin rutas del equipo."""
import unittest
from unittest import mock

from backend.tests.performance.auditoria import RAIZ, medidas as m

SHA = "a" * 40


def git(estado="", sha=SHA):
    def f(*args):
        if args[0] == "status":
            return estado
        if args[:2] == ("rev-parse", "HEAD"):
            return sha
        return "b" * 40
    return f


def prov(**k):
    return m.procedencia(git=k.pop("git", git()), huella=k.pop("huella", "h1"), argv=k.pop("argv", ["x"]), **k)


class ProcedenciaTest(unittest.TestCase):
    def test_commit_limpio_es_reproducible(self):
        p = prov()
        self.assertEqual((p["commit"], p["arbol_limpio"], p["reproducible"], p["cambios_en_medidor"]), (SHA, True, True, []))

    def test_cambio_solo_en_el_medidor_se_declara_y_sigue_reproducible(self):
        p = prov(git=git(" M backend/tests/performance/auditoria/medidas.py\n?? frontend/tests/lib/nuevo.cjs"))
        self.assertFalse(p["arbol_limpio"])
        self.assertTrue(p["reproducible"])
        self.assertEqual(len(p["cambios_en_medidor"]), 2)

    def test_archivo_no_permitido_no_es_reproducible(self):
        p = prov(git=git(" M backend/app/main.py"))
        self.assertFalse(p["reproducible"])
        self.assertEqual(p["ficheros_ajenos_modificados"], 1)
        with self.assertRaises(m.ProcedenciaError):
            prov(git=git(" M backend/app/main.py"), exigir=True)

    def test_sin_commit_no_es_reproducible(self):
        self.assertFalse(prov(git=git(sha=None))["reproducible"])
        with self.assertRaises(m.ProcedenciaError):
            prov(git=git(sha=None), exigir=True)

    def test_hash_cambiado_con_un_cambio_en_el_medidor(self):
        a, b = m.huella_medidor(), m.huella_medidor()
        self.assertEqual(a, b)
        with mock.patch.object(m, "MEDIDOR", ("backend/tests/performance/auditoria",)):
            self.assertNotEqual(m.huella_medidor(), a)

    def test_el_comando_no_lleva_rutas_del_equipo(self):
        c = m.sanear_comando([str(RAIZ / "x.py"), "--n", "5"])
        self.assertEqual(c[0], "<proyecto>" + str(RAIZ / "x.py")[len(str(RAIZ)):])
        self.assertNotIn(str(RAIZ), " ".join(c))
        m.comprobar_privacidad(" ".join(c))

    def test_comparacion_no_equivalente(self):
        def ej(**p):
            with mock.patch.object(m, "procedencia", return_value={"reproducible": True, "medidor_sha256": "a", **p}):
                e = m.Ejecucion("c")
            e.escenario("s", {"pared": m.resumir([1, 2, 3], "ms")})
            return e.datos
        base = ej()
        self.assertTrue(m.comparar(base, ej(), "s")["comparable"])
        self.assertIn("distinto medidor", m.comparar(base, ej(medidor_sha256="b"), "s")["motivos"])
        self.assertIn("alguna no es reproducible", m.comparar(base, ej(reproducible=False), "s")["motivos"])
        sin = dict(base)
        del sin["procedencia"]
        self.assertFalse(m.comparar(base, sin, "s")["comparable"])


if __name__ == "__main__":
    unittest.main()
