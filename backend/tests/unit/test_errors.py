"""T010: errores y defensas de la API. Sin FastAPI ni servicios reales."""
import unittest

from app.api.errors import ApiErrorException
from app.api.security import validar_peticion
from app.schemas.errors import ApiError


class ErroresTest(unittest.TestCase):
    def test_cuerpo_tiene_la_forma_fija(self):
        cuerpo = ApiErrorException(409, "conflicto", "Versión distinta.").cuerpo()
        self.assertEqual(set(cuerpo), {"code", "message", "request_id", "field_errors"})
        self.assertEqual(cuerpo["code"], "conflicto")

    def test_apierror_rechaza_campos_extra(self):
        with self.assertRaises(Exception):
            ApiError(code="x", message="y", user_id="42")


class SeguridadTest(unittest.TestCase):
    OK = dict(host="127.0.0.1:5182", origen="http://127.0.0.1:5180", cabecera_local="1")

    def test_peticion_local_valida(self):
        validar_peticion(**self.OK)
        validar_peticion(host="localhost:5182", origen=None, cabecera_local="1")

    def test_host_extranjero_se_rechaza(self):
        with self.assertRaises(ApiErrorException) as c:
            validar_peticion(**{**self.OK, "host": "ejemplo.com:5182"})
        self.assertEqual(c.exception.status, 403)

    def test_origen_extranjero_se_rechaza(self):
        with self.assertRaises(ApiErrorException):
            validar_peticion(**{**self.OK, "origen": "http://evil.example"})

    def test_sin_cabecera_local_se_rechaza(self):
        with self.assertRaises(ApiErrorException):
            validar_peticion(**{**self.OK, "cabecera_local": None})

    def test_comodin_no_vale_como_origen(self):
        with self.assertRaises(ApiErrorException):
            validar_peticion(**{**self.OK, "origen": "*"})


if __name__ == "__main__":
    unittest.main()
