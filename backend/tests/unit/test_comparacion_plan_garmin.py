"""Spec 0100 (T022): las categorías de la comparación, sin base ni red."""
import unittest

from app.domain.calculations import comparacion_plan as cp
from backend.tests.fixtures.plan_garmin import local, pasos, remota


def por_tipo(locales, garmin, anteriores=None):
    return [(d["tipo"], d["motivo"]) for d in cp.comparar(locales, garmin, anteriores)]


class ComparacionTest(unittest.TestCase):
    def test_coincidente_y_los_dos_solos(self):
        self.assertEqual(por_tipo([local("2099-03-02", garmin_id="101")], [remota("2099-03-02")]),
                         [("coincidente", "iguales")])
        self.assertEqual(por_tipo([local("2099-03-02")], []), [("solo_local", "solo_local")])
        self.assertEqual(por_tipo([], [remota("2099-03-02")]), [("solo_garmin", "solo_garmin")])

    def test_modificada_cancelada_y_desaparecida(self):
        enlazada = local("2099-03-02", garmin_id="101")
        self.assertEqual(por_tipo([enlazada], [remota("2099-03-02", contenido=pasos(800))]),
                         [("modificada", "distintas")])
        self.assertEqual(por_tipo([enlazada], [remota("2099-03-02", titulo="Cancelada · Series")]),
                         [("cancelada", "cancelada_garmin")])
        self.assertEqual(por_tipo([enlazada], [remota("2099-03-02", presente=False)]),
                         [("cancelada", "desaparecida")])
        self.assertEqual(por_tipo([enlazada], []), [("cancelada", "desaparecida")])

    def test_cambio_en_los_dos_lados_es_conflicto(self):
        antes, remoto = local("2099-03-02", garmin_id="101"), remota("2099-03-02")
        base = cp.comparar([antes], [remoto])[0]
        despues = {**antes, "pasos": pasos(600)}
        d, = cp.comparar([despues], [{**remoto, "pasos": pasos(800)}], {base["par"]: base})
        self.assertEqual((d["tipo"], d["motivo"], d["sugerida"]), ("conflicto", "cambio_ambos", None))

    def test_posible_duplicado_y_repetida_en_el_plan(self):
        self.assertEqual(por_tipo([local("2099-03-02", contenido=pasos(600))], [remota("2099-03-02")]),
                         [("posible_duplicado", "posible_duplicado")])
        repetidas = [local("2099-03-04"), local("2099-03-04")]
        self.assertEqual(por_tipo(repetidas, []), [("posible_duplicado", "duplicada_en_plan")] * 2)

    def test_una_fila_sin_garmin_no_cuenta_como_publicada(self):
        d, = cp.comparar([local("2099-03-02", garmin_id="manual-sin-garmin")], [])
        self.assertEqual(d["tipo"], "solo_local")
        self.assertIsNone(cp.identidad_garmin("manual-sin-garmin"))

    def test_cada_sesion_sale_una_vez_y_solo_hay_tres_acciones(self):
        locales = [local("2099-03-02", garmin_id="101"), local("2099-03-03")]
        garmin = [remota("2099-03-02"), remota("2099-03-05", garmin_id="102", programacion_id="502")]
        salida = cp.comparar(locales, garmin)
        self.assertEqual(sorted(d["local_id"] for d in salida if d["local_id"]), sorted(s["id"] for s in locales))
        self.assertEqual(sorted(d["copia_id"] for d in salida if d["copia_id"]), sorted(s["id"] for s in garmin))
        for d in salida:
            opciones, _ = cp.opciones(d["tipo"], d["motivo"], d["local"], d["garmin"])
            for o in opciones:
                self.assertLessEqual({x["accion"] for x in o["operaciones"]}, {"crear", "actualizar", "cancelar"})

    def test_conservar_ambas_guarda_en_el_plan_lo_de_garmin(self):
        crear = [{"accion": "crear", "direccion": "a_plan"}]
        self.assertEqual(cp.operaciones("solo_garmin", "solo_garmin", None, remota("2099-03-02"), "conservar_ambas"), crear)
        self.assertEqual(cp.operaciones("posible_duplicado", "posible_duplicado", local("2099-03-02"),
                                        remota("2099-03-02"), "conservar_ambas"), crear)
        self.assertEqual(cp.operaciones("modificada", "distintas", local("2099-03-02"), remota("2099-03-02"),
                                        "conservar_ambas"), [])
        with self.assertRaises(cp.Bloqueada):
            cp.operaciones("solo_local", "solo_local", local("2099-03-02"), None, "conservar_ambas")

    def test_una_plantilla_en_varias_fechas_no_se_cambia(self):
        with self.assertRaises(cp.Bloqueada):
            cp.operaciones("modificada", "distintas", local("2099-03-02"), remota("2099-03-02"), "conservar_plan",
                           compartido=True)


if __name__ == "__main__":
    unittest.main()
