"""Spec 0099: la migración, la lectura del plan y los casos de aceptación contra una base efímera y Garmin simulado."""
import threading
import uuid
from unittest import mock

from garminconnect import GarminConnectConnectionError

from app.domain.errors import Conflicto
from app.repositories import entrenamientos_pdf as repo
from app.repositories import huella, training_plan
from app.schemas.entrenamientos_pdf import PublicacionPdf
from app.services.publicacion_entrenamiento import Publicador
from backend.tests.integration.pg_efimero import ESQUEMA, OTRO, BaseEfimera
from backend.tests.unit.test_publicacion_entrenamiento import GarminFalso, error_http

MIGRACION = ESQUEMA.parent / "migrations" / "0099_plan_sesiones.sql"
FECHA = "2099-01-07"


def pasos(repeticiones=6, valor=400):
    return [{"tipo": "repeat", "repeticiones": repeticiones, "pasos": [
        {"tipo": "interval", "fin": "distance", "valor": valor, "ritmo": None},
        {"tipo": "recovery", "fin": "time", "valor": 90, "ritmo": None}]}]


class PlanSesionesTest(BaseEfimera):
    def setUp(self):
        for tabla in ("plan_sesiones", "publicaciones_pdf", "importaciones_pdf"):
            self.sql(f"DELETE FROM garmin.{tabla}")
        red = mock.patch("app.integrations.garmin_client.conectar", side_effect=AssertionError("Garmin real"))
        red.start()
        self.addCleanup(red.stop)

    def importar(self, contenido=None, nombre="Series"):
        """Una importación nueva: sesión de origen distinta cada vez."""
        sesion = {"id": str(uuid.uuid4()), "fecha": FECHA, "deporte": "carrera", "nombre": nombre,
                  "pasos": contenido or pasos(), "avisos": [], "publicable": True, "pagina_origen": 1,
                  "fila_calendario": 1, "columna_dia": "X", "posicion": 0, "evidencias": []}
        return repo.guardar_importacion([sesion])[0], sesion

    def peticion(self, origen=None, nombre="Series", fecha=FECHA, contenido=None):
        importacion, sesion = origen or self.importar(contenido)
        return PublicacionPdf(importacionId=importacion, sesionId=sesion["id"], confirmada=True, entrenamiento={
            "nombre": nombre, "fecha": fecha, "deporte": "carrera", "pasos": contenido or sesion["pasos"]})

    def fila(self, clave):
        return tuple(self.sql("SELECT estado, fase FROM garmin.plan_sesiones WHERE clave = CAST(:k AS UUID)",
                              k=str(clave))[0])

    def envejecer(self):
        self.sql("UPDATE garmin.plan_sesiones SET actualizado = now() - interval '10 minutes'")

    def test_la_migracion_es_idempotente_y_no_inventa_nada(self):
        historicas = [("programado", "1", "resuelta"), ("creado_sin_programar", "2", "programando"),
                      ("resultado_desconocido", None, "creando"), ("en_progreso", None, "creando"),
                      ("en_progreso", "3", "programando")]
        self.sql("DROP TABLE garmin.plan_sesiones")
        claves = {}
        for estado, identificador, fase in [*historicas, ("fallido", None, None)]:
            clave = str(uuid.uuid4())
            self.sql("INSERT INTO garmin.publicaciones_pdf (idempotency_key, user_id, sesion_id, estado, "
                     "garmin_workout_id, fecha_programada) SELECT CAST(:k AS UUID), id, gen_random_uuid(), :e, :w, "
                     "CAST(:f AS DATE) FROM garmin.users WHERE username = 'prueba'",
                     k=clave, e=estado, w=identificador, f=FECHA)
            if fase:
                claves[clave] = (estado, fase)
        self.aplicar(MIGRACION)
        self.aplicar(MIGRACION)
        self.aplicar(MIGRACION.with_name("0100_plan_garmin.sql"))  # la tabla recreada vuelve a tener `cancelada_en`
        self.assertEqual({str(k): (e, f) for k, e, f in self.sql(
            "SELECT clave, estado, fase FROM garmin.plan_sesiones")}, claves)
        self.assertEqual(self.sql("SELECT count(*) FROM garmin.plan_sesiones WHERE contenido IS NOT NULL")[0][0], 0)
        self.assertEqual(self.sql("SELECT count(*) FROM garmin.publicaciones_pdf")[0][0], 6)

    def test_dos_importaciones_iguales_suben_una_vez_aunque_cambie_el_nombre_y_se_limpie(self):
        garmin = GarminFalso()
        publicador = Publicador(repo, garmin)
        primera = publicador.publicar(uuid.uuid4(), self.peticion())
        self.assertEqual(primera["estado"], "programado")
        self.sql("DELETE FROM garmin.importaciones_pdf")
        self.sql("DELETE FROM garmin.publicaciones_pdf")
        segunda = publicador.publicar(uuid.uuid4(), self.peticion(nombre="Otro nombre"))
        self.assertEqual((segunda["duplicada"], segunda["estado"], segunda["idSesionPlan"]),
                         (True, "programado", primera["idSesionPlan"]))
        self.assertEqual((len(garmin.cliente.subidas), len(garmin.cliente.programadas)), (1, 1))
        self.assertEqual(self.sql("SELECT count(*) FROM garmin.plan_sesiones")[0][0], 1)
        sesion, = training_plan.leer_sesiones()
        self.assertEqual((sesion["estado"], sesion["fecha"], sesion["nombre"], sesion["pasos"]),
                         ("programado", FECHA, "Series", pasos()))

    def test_dos_confirmaciones_iguales_a_la_vez_suben_una_sola(self):
        garmin = GarminFalso()
        publicador = Publicador(repo, garmin)
        for vuelta in range(5):
            self.sql("DELETE FROM garmin.plan_sesiones")
            garmin.cliente.subidas.clear()
            peticiones = [self.peticion(), self.peticion()]
            salida, barrera = [], threading.Barrier(2)

            def confirmar(peticion):
                barrera.wait()
                salida.append(publicador.publicar(uuid.uuid4(), peticion))

            hilos = [threading.Thread(target=confirmar, args=(p,)) for p in peticiones]
            for h in hilos:
                h.start()
            for h in hilos:
                h.join(timeout=60)
            self.assertEqual((sorted(r["duplicada"] for r in salida), len(garmin.cliente.subidas)),
                             ([False, True], 1), vuelta)

    def test_lo_distinto_otra_fecha_y_otro_usuario_se_admiten(self):
        garmin = GarminFalso()
        publicador = Publicador(repo, garmin)
        for cambios in ({}, {"contenido": pasos(8)}, {"contenido": pasos(valor=1000)}, {"fecha": "2099-01-08"}):
            self.assertFalse(publicador.publicar(uuid.uuid4(), self.peticion(**cambios))["duplicada"], cambios)
        with self.como(OTRO):
            self.assertEqual(training_plan.leer_sesiones(), [])
            self.assertFalse(publicador.publicar(uuid.uuid4(), self.peticion())["duplicada"])
            self.assertEqual(len(training_plan.leer_sesiones()), 1)
        self.assertEqual(len(garmin.cliente.subidas), 5)
        self.assertEqual(len(training_plan.leer_sesiones()), 4)

    def test_respuesta_incierta_no_deja_volver_a_escribir(self):
        for fallo, estado_plan in (({"subir": TimeoutError()}, "resultado_desconocido"),
                                   ({"programar": error_http(500)}, "programacion_incierta")):
            with self.subTest(estado_plan):
                self.sql("DELETE FROM garmin.plan_sesiones")
                garmin, clave = GarminFalso(**fallo), uuid.uuid4()
                publicador = Publicador(repo, garmin)
                primera = publicador.publicar(clave, self.peticion())
                self.assertTrue(primera["incierta"])
                self.assertFalse(primera["puedeReprogramar"])
                antes = (len(garmin.cliente.subidas), len(garmin.cliente.programadas))
                self.assertTrue(publicador.publicar(uuid.uuid4(), self.peticion())["duplicada"])
                with self.assertRaises(Conflicto):
                    publicador.reprogramar(clave)
                self.assertEqual((len(garmin.cliente.subidas), len(garmin.cliente.programadas)), antes)
                self.assertEqual([s["estado"] for s in training_plan.leer_sesiones()], [estado_plan])
                self.assertEqual(len(publicador.pendientes()["pendientes"]), 1)

    def test_rechazo_de_programacion_admite_un_solo_reintento_sin_subir(self):
        garmin, clave = GarminFalso(programar=error_http(400)), uuid.uuid4()
        publicador = Publicador(repo, garmin)
        self.assertTrue(publicador.publicar(clave, self.peticion())["puedeReprogramar"])
        garmin.cliente.fallos.pop("programar")
        intento = repo.buscar_publicacion(clave)["intento"]
        self.assertEqual(repo.reservar_programacion(clave, intento), intento + 1)
        self.assertIsNone(repo.reservar_programacion(clave, intento))  # la otra petición llega tarde
        self.sql("UPDATE garmin.plan_sesiones SET estado = 'creado_sin_programar', fase = 'creada'")
        self.assertEqual(publicador.reprogramar(clave)["estado"], "programado")
        self.assertEqual(publicador.reprogramar(clave)["estado"], "programado")
        self.assertEqual((len(garmin.cliente.subidas), len(garmin.cliente.programadas)), (1, 2))

    def test_una_reserva_abandonada_se_libera_al_confirmar_de_nuevo(self):
        origen, perdida = self.importar(), uuid.uuid4()
        contenido = {"nombre": "Series", "deporte": "carrera", "pasos": origen[1]["pasos"]}
        self.assertIs(repo.reservar_publicacion(perdida, origen[1]["id"], FECHA, contenido), True)
        marca = huella.leer()
        self.envejecer()
        self.assertNotEqual(huella.leer()[-1], marca[-1])  # las vistas se rehacen sin que se escriba nada
        self.assertEqual(training_plan.leer_sesiones(), [])
        garmin = GarminFalso()
        r = Publicador(repo, garmin).publicar(uuid.uuid4(), self.peticion(origen))
        self.assertEqual((r["estado"], len(garmin.cliente.subidas)), ("programado", 1))
        self.assertEqual(self.fila(perdida), ("fallido", "resuelta"))

    def test_un_cierre_obsoleto_no_pisa_el_intento_nuevo(self):
        clave = uuid.uuid4()
        repo.reservar_publicacion(clave, uuid.uuid4(), FECHA, {"nombre": "a", "deporte": "carrera", "pasos": pasos()})
        self.assertFalse(repo.marcar_publicacion(clave, 1, "programado", 7))
        self.assertFalse(repo.cerrar_abandonada(clave, 0, "reservada", "fallido", "resuelta"))  # aún no ha caducado
        self.assertTrue(repo.marcar_fase(clave, 0, "creando", "reservada"))
        self.assertTrue(repo.guardar_identificador(clave, 0, 7))
        self.assertEqual(self.fila(clave), ("en_progreso", "creada"))

    def test_dos_filas_anteriores_iguales_no_se_reintentan(self):
        garmin, clave = GarminFalso(programar=error_http(400)), uuid.uuid4()
        publicador = Publicador(repo, garmin)
        publicador.publicar(clave, self.peticion())
        self.sql("UPDATE garmin.plan_sesiones SET huella = NULL")
        self.sql("INSERT INTO garmin.plan_sesiones (id, user_id, clave, origen_id, fecha, contenido, estado, fase, "
                 "garmin_id) SELECT gen_random_uuid(), user_id, gen_random_uuid(), gen_random_uuid(), fecha, "
                 "contenido, estado, fase, garmin_id FROM garmin.plan_sesiones")
        with self.assertRaises(Conflicto):
            publicador.reprogramar(clave)
        self.assertEqual(len(garmin.cliente.programadas), 1)
        self.assertEqual([p["puedeReprogramar"] for p in publicador.pendientes()["pendientes"]], [False, False])

    def test_una_desconexion_al_subir_queda_desconocida(self):
        garmin, clave = GarminFalso(subir=GarminConnectConnectionError("cortada")), uuid.uuid4()
        self.assertEqual(Publicador(repo, garmin).publicar(clave, self.peticion())["estado"], "resultado_desconocido")
        self.assertEqual(self.fila(clave), ("resultado_desconocido", "creando"))
