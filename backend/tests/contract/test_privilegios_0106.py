"""Spec 0106, T036 y T037: las integraciones del propietario no las usa una cuenta ordinaria, ni saltándose la lista
positiva. Sin red, sin Garmin, sin OpenAI y sin base: dobles que fallan si se les llama."""
import unittest

from app.api import security
from app.domain.identidad import Identidad, SoloPropietario, fijar, restablecer
from app.integrations import garmin_entrenamientos, ia_openai
from app.services import publicacion_entrenamiento, recalculo_service, sync_nube

A = Identidad(user_id=2, rol="usuario")
P = Identidad(user_id=1, rol="propietario")


class Llamado(Exception):
    pass


def prohibido(*_a, **_k):
    raise Llamado("se ha llegado al servicio externo")


class Repo:
    def __getattr__(self, nombre):
        return prohibido


class PrivilegiosTest(unittest.TestCase):
    def como(self, identidad, accion):
        marca = fijar(identidad) if identidad else None
        try:
            return accion()
        finally:
            if marca:
                restablecer(marca)

    def casos(self):
        return {
            "sincronizar": lambda: sync_nube.SincronizadorNube(base=prohibido, conectar=prohibido)(),
            "publicar": lambda: publicacion_entrenamiento.Publicador(Repo(), garmin=Repo()).publicar("k", object()),
            "reprogramar": lambda: publicacion_entrenamiento.Publicador(Repo(), garmin=Repo()).reprogramar("k"),
            "pendientes": lambda: publicacion_entrenamiento.Publicador(Repo(), garmin=Repo()).pendientes(),
            "ia": lambda: ia_openai.interpretar("texto inventado", abrir=prohibido),
            "garmin nube": lambda: garmin_entrenamientos.GarminNube().conectar(),
            "garmin pc": lambda: garmin_entrenamientos.Garmin().conectar(),
            "recálculo": lambda: recalculo_service.aplicar(garmin=Repo()),
        }

    def test_cuenta_ordinaria_se_para_antes_de_cualquier_llamada(self):
        for nombre, accion in self.casos().items():
            with self.subTest(nombre):
                with self.assertRaises(SoloPropietario):
                    self.como(A, accion)

    def test_propietario_y_pc_siguen_como_antes(self):
        for identidad in (P, None):
            for nombre, accion in self.casos().items():
                with self.subTest(nombre, identidad=identidad):
                    try:
                        self.como(identidad, accion)
                    except SoloPropietario:
                        self.fail("el propietario o el PC no pueden quedar bloqueados")
                    except Exception:  # noqa: BLE001 — sigue hasta los dobles o falla por otra cosa: ya no es esta barrera
                        pass

    def test_matriz_cuenta_ordinaria(self):
        solo_propietario = {(m, r) for m, r, q in security.OPERACIONES if "usuario" not in q}
        self.assertEqual(solo_propietario, {
            ("POST", "/api/v1/entrenamientos-pdf/interpretar"), ("GET", "/api/v1/entrenamientos-pdf/publicaciones"),
            ("POST", "/api/v1/entrenamientos-pdf/publicaciones"),
            ("POST", "/api/v1/entrenamientos-pdf/publicaciones/[A-Za-z0-9_-]{1,64}/programar"),
            ("POST", "/api/v1/recalculo"), ("POST", "/api/v1/sync"),
            ("POST", "/api/v1/garmin-personal/comprobacion")})  # spec 0107
        lectura_mcp = {r for m, r, q in security.OPERACIONES if "mcp" in q}
        self.assertTrue(all(m == "GET" for m, r, q in security.OPERACIONES if "mcp" in q))
        self.assertNotIn("/api/v1/dashboard", lectura_mcp)


if __name__ == "__main__":
    unittest.main()
