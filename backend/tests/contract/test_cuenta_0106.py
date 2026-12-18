"""Contrato de la cuenta propia (spec 0106, T048): rutas, entradas estrictas y sin datos internos. Sin base."""
import unittest

from pydantic import ValidationError

from app.main import app
from app.schemas.cuenta import CuentaCambio, EliminacionEntrada, ExportacionInicio, PrivacidadCambio
from app.services import eliminacion_cuenta


class Cuenta0106(unittest.TestCase):
    def test_rutas(self):
        rutas = app.openapi()["paths"]
        self.assertIn("post", rutas["/api/v1/cuenta/exportacion"])
        self.assertIn("get", rutas["/api/v1/cuenta/exportacion"])
        eliminar = rutas["/api/v1/cuenta/eliminacion"]["post"]
        self.assertIn("200", eliminar["responses"])
        self.assertIn("Idempotency-Key", [p["name"] for p in eliminar["parameters"]])

    def test_entradas_estrictas(self):
        for modelo, datos in ((CuentaCambio, {"rol": "propietario"}), (CuentaCambio, {"email": "x@y.z"}),
                              (PrivacidadCambio, {"finalidad": "otra", "aceptada": True, "version_aviso": "v1"}),
                              (ExportacionInicio, {"confirmar": False}), (ExportacionInicio, {"confirmar": True, "user_id": 2}),
                              (EliminacionEntrada, {"confirmacion": "x", "user_id": 3})):
            with self.subTest(modelo=modelo.__name__, datos=datos):
                with self.assertRaises(ValidationError):
                    modelo(**datos)

    def test_sin_identidad_no_se_elimina_nada(self):
        from app.domain.identidad import SoloPropietario
        with self.assertRaises(SoloPropietario):
            eliminacion_cuenta.eliminar(eliminacion_cuenta.CONFIRMACION)


if __name__ == "__main__":
    unittest.main()
