"""Spec 0100 (T009): migración, aislamiento, reejecución, unicidad y transiciones, contra una base efímera."""
import uuid

from app.repositories import plan_garmin as repo_plan
from app.repositories import sincronizacion_plan as repo_registro
from backend.tests.fixtures.plan_garmin import DESDE, HASTA, pasos
from backend.tests.integration.pg_efimero import ESQUEMA, OTRO, BaseEfimera

MIGRACION = ESQUEMA.parent / "migrations" / "0100_plan_garmin.sql"
TABLAS = ("plan_garmin_operaciones", "plan_garmin_diferencias", "plan_garmin_copia", "plan_garmin_descargas")


def descargada(fecha="2099-03-02"):
    return {"identidad": f"w:101:{fecha}", "garmin_id": "101", "programacion_id": "501", "fecha": fecha,
            "titulo": "Series", "deporte": "carrera", "pasos": pasos(), "estado_detalle": "completo"}


def operacion():
    return {"diferencia_id": None, "par": "l:1", "accion": "crear", "direccion": "a_garmin", "fecha": "2099-03-02",
            "titulo": "Series", "local_id": None, "copia_id": None, "huella_local": "a", "huella_garmin": None}


class RepositoriosPlanGarminTest(BaseEfimera):
    def setUp(self):
        for tabla in TABLAS:
            self.sql(f"DELETE FROM garmin.{tabla}")

    def test_la_migracion_se_puede_repetir(self):
        self.aplicar(MIGRACION)
        self.aplicar(MIGRACION)

    def test_repetir_la_descarga_no_duplica_y_lo_que_falta_se_marca(self):
        repo_plan.guardar_descarga(DESDE, HASTA, [descargada()])
        repo_plan.guardar_descarga(DESDE, HASTA, [descargada()])
        self.assertEqual(len(repo_plan.copia()), 1)
        repo_plan.guardar_descarga(DESDE, HASTA, [])
        sesion, = repo_plan.copia()
        self.assertFalse(sesion["presente"])

    def test_un_fallo_conserva_la_copia_y_dice_que_no_esta_al_dia(self):
        repo_plan.guardar_descarga(DESDE, HASTA, [descargada()])
        repo_plan.anotar_fallo(DESDE, HASTA)
        self.assertFalse(repo_plan.ultima_descarga()["actualizada"])
        self.assertEqual(len(repo_plan.copia()), 1)

    def test_cada_usuario_ve_lo_suyo(self):
        repo_plan.guardar_descarga(DESDE, HASTA, [descargada()])
        op = repo_registro.crear_operacion(operacion())
        with self.como(OTRO):
            self.assertEqual(repo_plan.copia(), [])
            self.assertIsNone(repo_plan.ultima_descarga())
            self.assertIsNone(repo_registro.operacion(op["id"]))
            self.assertFalse(repo_registro.transicion(op["id"], "pendiente", 0, "confirmada"))

    def test_una_transicion_vieja_no_cambia_nada_y_solo_hay_una_abierta(self):
        primera = repo_registro.crear_operacion(operacion())
        segunda = repo_registro.crear_operacion(operacion())
        self.assertTrue(repo_registro.transicion(primera["id"], "pendiente", 0, "confirmada", confirmar=True))
        self.assertFalse(repo_registro.transicion(primera["id"], "pendiente", 0, "confirmada"))
        self.assertFalse(repo_registro.transicion(segunda["id"], "pendiente", 0, "confirmada", confirmar=True))
        self.assertTrue(repo_registro.hay_abierta("l:1", str(uuid.uuid4())))

    def test_lo_que_se_corta_en_curso_queda_incierto(self):
        op = repo_registro.crear_operacion(operacion())
        repo_registro.transicion(op["id"], "pendiente", 0, "en_curso", sumar_intento=True)
        self.sql("UPDATE garmin.plan_garmin_operaciones SET actualizado = now() - interval '10 minutes'")
        repo_registro.cerrar_abandonadas()
        self.assertEqual(repo_registro.operacion(op["id"])["estado"], "incierta")
