"""Leer PDF en la nube con OpenAI (spec 0103, D6). Sin red: la llamada se sustituye por un doble."""
import io
import json
import logging
import os
import unittest
import urllib.error
from unittest import mock

from app.integrations import ia_openai
from app.integrations.ollama_local import IaNoDisponible, RespuestaNoValida

CLAVE = "sk-prueba-que-no-debe-salir"


class Respuesta(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


def respuesta(contenido):
    return Respuesta(json.dumps({"choices": [{"message": {"content": json.dumps(contenido)}}]}).encode())


class IaOpenAITest(unittest.TestCase):
    def setUp(self):
        marca = ia_openai.CLAVE.set(CLAVE)
        self.addCleanup(ia_openai.CLAVE.reset, marca)

    def test_esquema_estricto_hace_todo_obligatorio(self):
        estricto = ia_openai.esquema_estricto()
        paso = estricto["properties"]["sesiones"]["items"]["properties"]["pasos"]["items"]
        self.assertEqual(set(paso["required"]), set(paso["properties"]))
        self.assertNotEqual(set(ia_openai.ESQUEMA["properties"]["sesiones"]["items"]["properties"]["pasos"]["items"]
                                ["required"]), set(paso["properties"]))  # el original no cambia

    def test_pide_el_esquema_y_limpia_lo_que_obliga_el_modo_estricto(self):
        enviadas = []

        def abrir(peticion, _):
            enviadas.append(peticion)
            return respuesta({"sesiones": [{"nombre": "Series", "deporte": "carrera", "estructura_compatible": True,
                                            "ambiguo": False, "pasos": [
                {"tipo": "warmup", "fin": "time", "valor": 600, "ritmo_lento_s": None, "ritmo_rapido_s": None,
                 "evidencia": "10'", "repeticiones": None, "pasos": []}]}]})
        datos = ia_openai.interpretar("10' suave", abrir=abrir)
        self.assertEqual(datos["sesiones"][0]["pasos"][0],
                         {"tipo": "warmup", "fin": "time", "valor": 600, "evidencia": "10'"})
        cuerpo = json.loads(enviadas[0].data)
        self.assertTrue(cuerpo["response_format"]["json_schema"]["strict"])
        self.assertEqual(cuerpo["messages"][1]["content"], "10' suave")
        self.assertEqual(enviadas[0].get_header("Authorization"), f"Bearer {CLAVE}")

    def test_sin_clave_no_llama(self):
        ia_openai.CLAVE.set(None)
        abrir = mock.Mock()
        with self.assertRaisesRegex(IaNoDisponible, "Falta la clave"):
            ia_openai.interpretar("x", abrir=abrir)
        abrir.assert_not_called()

    def test_errores_con_mensaje_fijo_y_sin_la_clave_en_el_registro(self):
        for codigo, texto in ((401, "no es válida"), (429, "limitado"), (500, "no está disponible")):
            error = urllib.error.HTTPError(ia_openai.URL, codigo, CLAVE, {}, None)
            with self.subTest(codigo), self.assertLogs("ia", logging.WARNING) as r, \
                    self.assertRaisesRegex(IaNoDisponible, texto) as e:
                ia_openai.interpretar("x", abrir=mock.Mock(side_effect=error))
            self.assertNotIn(CLAVE, str(e.exception) + "".join(r.output))

    def test_respuesta_rara_o_rechazo(self):
        for cuerpo in (b"no json", json.dumps({"choices": [{"message": {"refusal": "no", "content": None}}]}).encode()):
            with self.subTest(cuerpo[:10]), self.assertRaises(RespuestaNoValida):
                ia_openai.interpretar("x", abrir=lambda *_: Respuesta(cuerpo))


class EventoPdfTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parche = mock.patch.dict(os.environ, {"GARMIN_API_MODO": "lambda",
                                                  "GARMIN_API_ORIGEN": "https://panel.ejemplo.invalid"})
        cls.parche.start()
        from app import lambda_handler
        from app.config import settings
        cls.lh, cls.s = lambda_handler, settings

    @classmethod
    def tearDownClass(cls):
        cls.parche.stop()

    def test_la_clave_solo_vale_al_leer_el_pdf(self):
        self.assertEqual(self.lh.clave_ia({"clave_ia": CLAVE}, "POST", self.s.RUTA_PDF), CLAVE)
        self.assertIsNone(self.lh.clave_ia({}, "POST", self.s.RUTA_PDF))
        for metodo, ruta, clave in (("POST", "/api/v1/notas", CLAVE), ("GET", self.s.RUTA_PDF, CLAVE),
                                    ("POST", self.s.RUTA_PDF, 7), ("POST", self.s.RUTA_PDF, "x" * 600)):
            self.assertIs(self.lh.clave_ia({"clave_ia": clave}, metodo, ruta), False)

    def test_leer_pdf_ya_no_es_solo_del_pc_pero_publicar_si(self):
        self.assertFalse(self.s.solo_desde_el_pc("POST", self.s.RUTA_PDF))
        self.assertTrue(self.s.solo_desde_el_pc("POST", "/api/v1/entrenamientos-pdf/publicaciones"))


if __name__ == "__main__":
    unittest.main()
