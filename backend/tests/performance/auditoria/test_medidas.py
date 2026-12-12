"""T009: la estadística y el formato de las evidencias, con vectores conocidos."""
import json
import math
import platform
import tempfile
import unittest
from unittest import mock
from pathlib import Path

from backend.tests.performance.auditoria import RAIZ, medidas as m


class EstadisticaTest(unittest.TestCase):
    def test_percentiles_conocidos(self):
        r = m.resumir(list(range(1, 201)), "ms")
        self.assertEqual((r["p50"], r["p95"], r["p99"], r["min"], r["max"], r["iqr"]), (100, 190, 198, 1, 200, 100))

    def test_con_pocas_muestras_no_hay_percentiles_altos(self):
        for n, hay95, hay99 in ((0, False, False), (1, False, False), (5, False, False), (20, True, False),
                                (50, True, False), (200, True, True)):
            with self.subTest(n=n):
                r = m.resumir([1.0] * n, "ms")
                self.assertEqual(r["p95"] is not None, hay95)
                self.assertEqual(r["p99"] is not None, hay99)
                self.assertEqual(r["p50"] is None, n == 0)
                self.assertEqual(r["iqr"] is None, n < 4)

    def test_empates_atipicos_y_ceros(self):
        r = m.resumir([0, 0, 0, 0, 1000], "bytes")
        self.assertEqual((r["p50"], r["max"], r["min"]), (0, 1000, 0))  # el atípico no se quita

    def test_valores_imposibles(self):
        for malo in (math.nan, math.inf, -1, None, "3"):
            with self.subTest(malo=malo), self.assertRaises(ValueError):
                m.resumir([malo], "ms")
        with self.assertRaises(ValueError):
            m.resumir([1], "")

    def test_fallos_y_timeouts_se_cuentan_aparte(self):
        turno = iter([None, TimeoutError(), KeyError("dato privado inventado"), None])

        def accion():
            e = next(turno)
            if e:
                raise e

        r = m.medir(accion, 4)["pared"]
        self.assertEqual((r["n_intentado"], r["n_exitoso"]), (4, 2))
        self.assertEqual(r["errores"], {"timeout": 1, "KeyError": 1})
        self.assertNotIn("privado", json.dumps(r))

    def test_el_calentamiento_no_cuenta(self):
        veces = []
        r = m.medir(lambda: veces.append(1), 5, calentamiento=3)
        self.assertEqual((len(veces), r["pared"]["n_exitoso"]), (8, 5))

    def test_lo_no_disponible_no_es_cero(self):
        self.assertIsNone(m.no_disponible("bytes", "no se ve")["valor"])


class EvidenciaTest(unittest.TestCase):
    def ejecucion(self, valores, **configuracion):
        with mock.patch.object(m, "procedencia", return_value={"reproducible": True, "medidor_sha256": "a"}):
            e = m.Ejecucion("prueba", **configuracion)
        e.escenario("x.uno", {"pared": m.resumir(valores, "ms")}, tamano=100)
        return e

    def test_formato(self):
        with tempfile.TemporaryDirectory() as d:
            self.ejecucion([1, 2, 3], tamano=100).guardar(Path(d) / "r.json")
            r = json.loads((Path(d) / "r.json").read_text(encoding="utf-8"))
        self.assertEqual(r["schema_version"], 2)
        self.assertTrue({"run_id", "commit", "fecha", "entorno", "configuracion", "escenarios"} <= set(r))
        self.assertNotIn("hostname", r["entorno"])

    def test_no_escribe_cadenas_ni_rutas_ni_nombres(self):
        for secreto in ("postgresql://u:c@127.0.0.1/x", str(RAIZ / "fichero"), str(Path.home() / "x"), platform.node()):
            if len(secreto) < 4:
                continue
            with self.subTest(secreto[:12]), tempfile.TemporaryDirectory() as d:
                e = m.Ejecucion("prueba")
                e.escenario("x", {}, nota=secreto)
                with self.assertRaises(ValueError):
                    e.guardar(Path(d) / "r.json")
                self.assertFalse((Path(d) / "r.json").exists())

    def test_escenario_repetido(self):
        with self.assertRaises(ValueError):
            self.ejecucion([1]).escenario("x.uno", {})

    def test_comparar_solo_lo_equivalente(self):
        a = self.ejecucion([10, 10, 10], tamano=100).datos
        b = self.ejecucion([15, 15, 15], tamano=100).datos
        c = m.comparar(a, b, "x.uno")
        self.assertEqual((c["comparable"], c["diferencia"], c["relativa"]), (True, 5, 0.5))
        otra = self.ejecucion([10], tamano=500).datos
        self.assertFalse(m.comparar(a, otra, "x.uno")["comparable"])
        self.assertFalse(m.comparar(a, b, "no.esta")["comparable"])
        cero = self.ejecucion([0], tamano=100).datos
        self.assertIsNone(m.comparar(cero, b, "x.uno")["relativa"])


if __name__ == "__main__":
    unittest.main()
