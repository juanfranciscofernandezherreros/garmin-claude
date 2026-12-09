r"""Fixtures del frontend React (spec 0093, T003): salen del generador y no llevan nada sensible.

  .\.venv\Scripts\python.exe -m unittest discover -s frontend/tests
"""
import json
import re
import sys
import unittest
from pathlib import Path

CARPETA = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(CARPETA.parents[2]))
from frontend.tests.fixtures import generar  # noqa: E402

# Credenciales, identidad y posición: nada de esto puede aparecer en un fixture, venga de donde venga
SENSIBLE = re.compile(r"(?i)postgres(ql)?://|password|contraseña|garmin_db_url|garmin_tokens|oauth|secret|bearer "
                      r"|[\w.+-]+@[\w-]+\.\w+|user_?id|ownerid|displayname|fullname|latitude|longitude|\b[a-z]:\\\\users")


def versionados():
    return {p.relative_to(CARPETA).as_posix(): p.read_text(encoding="utf-8") for p in CARPETA.rglob("*.json")}


class FixturesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.generados = generar.generar()
        cls.ficheros = versionados()

    def test_son_exactamente_los_del_generador(self):
        # Si falla tras cambiar la API o los datos inventados: ejecutar generar.py y revisar la diferencia
        self.assertEqual(sorted(self.ficheros), sorted(self.generados))
        for ruta, contenido in self.generados.items():
            with self.subTest(ruta=ruta):
                self.assertTrue(json.loads(self.ficheros[ruta]) == json.loads(generar.texto(contenido)),
                                f"{ruta} no es el que da el generador")

    def test_dicen_que_son_inventados(self):
        for ruta, texto in self.ficheros.items():
            with self.subTest(ruta=ruta):
                self.assertEqual(json.loads(texto)["_aviso"], generar.AVISO)

    def test_sin_credenciales_identidad_ni_posicion(self):
        for ruta, texto in self.ficheros.items():
            with self.subTest(ruta=ruta):
                encontrado = SENSIBLE.search(texto)
                self.assertIsNone(encontrado and encontrado.group(0))

    def test_el_filtro_detecta_lo_sensible(self):
        for muestra in ("postgresql://u:c@h/b", "alguien@ejemplo.es", '"startLatitude": 1', '"ownerId": 1'):
            with self.subTest(muestra=muestra):
                self.assertRegex(muestra, SENSIBLE)

    def test_cada_error_que_la_pagina_distingue(self):
        casos = json.loads(self.ficheros["errores.json"])["casos"]
        self.assertEqual({k: (v["estado"], v["cuerpo"]["code"]) for k, v in casos.items()}, {
            "base_no_disponible": (503, "sin_base"), "sin_datos": (503, "sin_datos"),
            "validacion": (422, "validacion"), "regla": (400, "regla"), "no_existe": (404, "no_existe"),
            "conflicto": (409, "conflicto"), "origen_no_permitido": (403, "no_permitido"),
            "sincronizacion_fallida": (503, "sin_sincronizar"), "interno": (500, "interno")})

    def test_las_respuestas_correctas_son_200_y_la_comparacion_cubre_los_dos_casos(self):
        for ruta, texto in self.ficheros.items():
            if ruta != "errores.json":
                with self.subTest(ruta=ruta):
                    self.assertEqual(json.loads(texto)["estado"], 200)
        comparable = {r: json.loads(self.ficheros[f"completo/{r}.json"])["cuerpo"]["comparable"]
                      for r in ("comparacion", "comparacion-no-comparable")}
        self.assertEqual(comparable, {"comparacion": True, "comparacion-no-comparable": False})


if __name__ == "__main__":
    unittest.main()
