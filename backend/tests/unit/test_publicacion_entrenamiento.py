"""Spec 0098, historia 2: crear en Garmin la sesión confirmada. Garmin simulado y la red cerrada."""
import unittest
import uuid
from unittest import mock

from garminconnect import GarminConnectConnectionError

from app.domain.errors import Conflicto, NoExiste, ReglaIncumplida
from app.integrations import garmin_entrenamientos as g
from app.schemas.entrenamientos_pdf import PublicacionPdf
from app.services.importador_pdf_entrenamientos import extraer_paginas, sesiones_de
from app.services.publicacion_entrenamiento import NoCompatible, Publicador
from backend.tests.unit.dobles_pdf import ClienteGarmin, RepoMemoria, ia
from backend.tests.unit.pdf_sintetico import SERIES, calendario, pdf

PDF = pdf([calendario("ENERO 2099", [[5, 6, 7, 8, 9, 10, 11]], {(0, 2): SERIES})])


class GarminFalso(g.Garmin):
    """El adaptador real (construcción y errores) con un cliente simulado."""

    def __init__(self, sin_sesion=False, **fallos):
        self.cliente, self.sin_sesion, self.conexiones = ClienteGarmin(**fallos), sin_sesion, 0

    def conectar(self):
        self.conexiones += 1
        if self.sin_sesion:
            raise g.SinSesion
        return self.cliente


def error_http(estado):
    error = GarminConnectConnectionError(f"API Error {estado}")
    error.response = mock.Mock(status_code=estado)
    return error


class PublicarTest(unittest.TestCase):
    def setUp(self):
        for objetivo in ("socket.socket.connect", "socket.create_connection"):
            red = mock.patch(objetivo, side_effect=AssertionError("llamada de red en una prueba"))
            red.start()
            self.addCleanup(red.stop)
        self.repo = RepoMemoria()
        sesiones = sesiones_de(extraer_paginas(PDF), ia)
        self.importacion, _ = self.repo.guardar_importacion(sesiones)
        self.sesion = sesiones[0]

    def peticion(self, confirmada=True, **cambios):
        entrenamiento = {"nombre": "Series revisadas", "fecha": "2099-01-07", "deporte": "carrera",
                         "pasos": self.sesion["pasos"], **cambios}
        return PublicacionPdf(importacionId=self.importacion, sesionId=self.sesion["id"], confirmada=confirmada,
                              entrenamiento=entrenamiento)

    def test_crea_y_programa_solo_lo_revisado(self):
        garmin = GarminFalso()
        pasos = [{"tipo": "warmup", "fin": "lap.button"}, *self.sesion["pasos"],
                 {"tipo": "interval", "fin": "distance", "valor": 1000, "ritmo": {"lento": 300, "rapido": 240}}]
        r = Publicador(self.repo, garmin).publicar(uuid.uuid4(), self.peticion(pasos=pasos, fecha="2099-01-08"))
        self.assertEqual((r["estado"], r["fechaProgramada"]), ("programado", "2099-01-08"))
        enviado, = garmin.cliente.subidas
        self.assertEqual(enviado["workoutName"], "Series revisadas")
        self.assertEqual(enviado["sportType"]["sportTypeKey"], "running")
        vuelta, grupo, ritmo = enviado["workoutSegments"][0]["workoutSteps"]
        self.assertEqual(vuelta["endCondition"]["conditionTypeKey"], "lap.button")
        self.assertNotIn("endConditionValue", vuelta)
        self.assertEqual((grupo["numberOfIterations"], grupo["stepOrder"], grupo["childStepId"]), (6, 2, 1))
        self.assertEqual([(p["stepOrder"], p["childStepId"], p["endConditionValue"]) for p in grupo["workoutSteps"]],
                         [(3, 1, 400.0), (4, 1, 90.0)])
        self.assertEqual((ritmo["stepOrder"], ritmo["targetType"]["workoutTargetTypeKey"]), (5, "pace.zone"))
        self.assertEqual((ritmo["targetValueOne"], ritmo["targetValueTwo"]), (1000 / 300, 1000 / 240))
        self.assertEqual(garmin.cliente.programadas, [(4242, "2099-01-08")])

    def test_sin_confirmacion_no_se_toca_garmin(self):
        garmin = GarminFalso()
        for valor in (False, None):
            with self.subTest(valor=valor), self.assertRaises(ReglaIncumplida):
                Publicador(self.repo, garmin).publicar(uuid.uuid4(), self.peticion(confirmada=valor))
        self.assertEqual((garmin.conexiones, self.repo.publicaciones), (0, {}))

    def test_doble_confirmacion_con_la_misma_u_otra_clave_sube_una_vez(self):
        garmin, clave = GarminFalso(), uuid.uuid4()
        publicador = Publicador(self.repo, garmin)
        primera = publicador.publicar(clave, self.peticion())
        self.assertEqual(publicador.publicar(clave, self.peticion()), primera)
        otra = publicador.publicar(uuid.uuid4(), self.peticion(nombre="Otro nombre"))
        self.assertEqual((otra["duplicada"], otra["estado"], otra["idSesionPlan"]),
                         (True, "programado", primera["idSesionPlan"]))
        self.assertEqual(len(garmin.cliente.subidas), 1)

    def test_clave_usada_con_otra_sesion(self):
        clave = uuid.uuid4()
        publicador = Publicador(self.repo, GarminFalso())
        publicador.publicar(clave, self.peticion())
        with self.assertRaises(Conflicto):
            publicador.publicar(clave, self.peticion().model_copy(update={"sesionId": uuid.uuid4()}))

    def test_en_curso_no_se_repite_y_a_medias_queda_como_conste(self):
        contenido = self.peticion().entrenamiento.model_dump(mode="json")
        del contenido["fecha"]
        for fase, estado in (("reservada", "fallido"), ("creando", "resultado_desconocido")):
            with self.subTest(fase=fase):
                self.repo.publicaciones.clear()
                self.repo.abandonada = False
                garmin, clave = GarminFalso(), uuid.uuid4()
                publicador = Publicador(self.repo, garmin)
                self.repo.reservar_publicacion(clave, self.sesion["id"], "2099-01-07", contenido)
                self.repo.publicaciones[str(clave)]["fase"] = fase
                with self.assertRaises(Conflicto):
                    publicador.publicar(clave, self.peticion())
                self.repo.abandonada = True
                self.assertEqual(publicador.publicar(clave, self.peticion())["estado"], estado)
                self.assertEqual(garmin.conexiones, 0)

    def test_programacion_fallida_es_exito_parcial_y_no_vuelve_a_subir(self):
        garmin, clave = GarminFalso(programar=error_http(500)), uuid.uuid4()
        publicador = Publicador(self.repo, garmin)
        for _ in range(2):
            self.assertEqual(publicador.publicar(clave, self.peticion())["estado"], "creado_sin_programar")
        self.assertEqual((len(garmin.cliente.subidas), len(garmin.cliente.programadas)), (1, 1))
        self.assertEqual(self.repo.publicaciones[str(clave)]["garmin_workout_id"], "4242")

    def test_respuesta_incierta_no_reintenta(self):
        for error in (TimeoutError(), error_http(500), error_http(408), GarminConnectConnectionError("cortada"),
                      KeyError("workoutId")):
            with self.subTest(error=repr(error)):
                self.repo.publicaciones.clear()
                garmin, clave = GarminFalso(subir=error), uuid.uuid4()
                publicador = Publicador(self.repo, garmin)
                for _ in range(2):
                    self.assertEqual(publicador.publicar(clave, self.peticion())["estado"], "resultado_desconocido")
                self.assertTrue(publicador.publicar(uuid.uuid4(), self.peticion())["duplicada"])
                self.assertEqual((len(garmin.cliente.subidas), garmin.cliente.programadas), (1, []))

    def test_sin_ritmo_no_se_inventa_la_duracion(self):
        pasos = [{"tipo": "interval", "fin": "distance", "valor": 1000, "ritmo": None},
                 {"tipo": "recovery", "fin": "time", "valor": 90, "ritmo": None}]
        self.assertEqual(g.construir("Series", pasos).estimatedDurationInSecs, 90)

    def test_solo_distancias_sin_ritmo_se_envia_sin_duracion(self):
        pasos = [{"tipo": "repeat", "repeticiones": 6,
                  "pasos": [{"tipo": "interval", "fin": "distance", "valor": 1000, "ritmo": None}]}]
        garmin = GarminFalso()
        garmin.subir(garmin.conectar(), "Series", pasos)
        self.assertNotIn("estimatedDurationInSecs", garmin.cliente.subidas[0])

    def test_reintentar_la_programacion_no_vuelve_a_subir(self):
        clave = uuid.uuid4()
        Publicador(self.repo, GarminFalso(programar=error_http(400))).publicar(clave, self.peticion())
        sigue_mal = Publicador(self.repo, GarminFalso(programar=error_http(400))).reprogramar(clave)
        self.assertEqual(sigue_mal["estado"], "creado_sin_programar")
        garmin = GarminFalso()
        publicador = Publicador(self.repo, garmin)
        for _ in range(2):
            self.assertEqual(publicador.reprogramar(clave)["estado"], "programado")
        self.assertEqual((garmin.cliente.subidas, garmin.cliente.programadas), ([], [("4242", "2099-01-07")]))

    def test_una_programacion_incierta_no_se_reintenta(self):
        clave, garmin = uuid.uuid4(), GarminFalso()
        r = Publicador(self.repo, GarminFalso(programar=error_http(500))).publicar(clave, self.peticion())
        self.assertEqual((r["estado"], r["incierta"], r["puedeReprogramar"]), ("creado_sin_programar", True, False))
        with self.assertRaises(Conflicto):
            Publicador(self.repo, garmin).reprogramar(clave)
        self.assertEqual(garmin.conexiones, 0)

    def test_solo_se_programa_lo_creado(self):
        clave, garmin = uuid.uuid4(), GarminFalso()
        with self.assertRaises(NoExiste):
            Publicador(self.repo, garmin).reprogramar(clave)
        Publicador(self.repo, GarminFalso(subir=TimeoutError())).publicar(clave, self.peticion())
        with self.assertRaises(Conflicto):
            Publicador(self.repo, garmin).reprogramar(clave)
        self.assertEqual(garmin.conexiones, 0)

    def test_rechazo_y_sin_sesion_quedan_como_fallidos_y_dejan_volver_a_intentar(self):
        for garmin in (GarminFalso(subir=error_http(400)), GarminFalso(sin_sesion=True)):
            self.repo.publicaciones.clear()
            r = Publicador(self.repo, garmin).publicar(uuid.uuid4(), self.peticion())
            self.assertEqual(r["estado"], "fallido")
            self.assertEqual(garmin.cliente.programadas, [])
            bueno = Publicador(self.repo, GarminFalso()).publicar(uuid.uuid4(), self.peticion())
            self.assertEqual(bueno["estado"], "programado")

    def test_sesion_ajena_caducada_o_incompatible(self):
        garmin = GarminFalso()
        publicador = Publicador(self.repo, garmin)
        with self.assertRaises(NoExiste):
            publicador.publicar(uuid.uuid4(), self.peticion().model_copy(update={"importacionId": uuid.uuid4()}))
        self.repo.importaciones[self.importacion][self.sesion["id"]]["avisos"] = ["estructura_no_compatible"]
        with self.assertRaises(NoCompatible):
            publicador.publicar(uuid.uuid4(), self.peticion())
        self.assertEqual(garmin.conexiones, 0)


if __name__ == "__main__":
    unittest.main()
