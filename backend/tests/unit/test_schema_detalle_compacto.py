"""Spec 0096, P37: schema.sql lleva la misma expresión que usa el código para compactar el detalle."""
import unittest
from pathlib import Path

from app.repositories import garmin_data

SCHEMA = Path(__file__).resolve().parents[2] / "db" / "schema.sql"


class EsquemaDetalleCompactoTest(unittest.TestCase):
    def test_la_funcion_del_esquema_es_la_expresion_del_codigo(self):
        sql = SCHEMA.read_text(encoding="utf-8").replace("\r\n", "\n")
        self.assertIn("AS $$\nSELECT " + garmin_data.CUERPO_COMPACTAR + "\n$$;", sql)

    def test_es_idempotente_y_tiene_su_disparador(self):
        sql = SCHEMA.read_text(encoding="utf-8")
        for texto in ("ADD COLUMN IF NOT EXISTS detalle_compacto JSONB", "CREATE OR REPLACE FUNCTION garmin.compactar_detalle",
                      "DROP TRIGGER IF EXISTS actividades_detalle_compacto", "BEFORE INSERT OR UPDATE OF detalle",
                      "AND detalle_compacto IS NULL"):
            self.assertIn(texto, sql)

    def test_el_relleno_no_toca_actualizado(self):
        sql = SCHEMA.read_text(encoding="utf-8")
        relleno = sql[sql.index("UPDATE garmin.actividades SET detalle = detalle"):].split(";")[0]
        self.assertNotIn("actualizado", relleno)


if __name__ == "__main__":
    unittest.main()
