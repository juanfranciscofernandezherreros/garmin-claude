-- Spec 0100: PLAN solo tiene «Sincronizar». Borra las tablas de la comparación anterior. NO SE PUEDE DESHACER: copia
-- antes. Se puede repetir. No toca Garmin ni las sesiones del plan.
DROP TABLE IF EXISTS garmin.plan_garmin_operaciones;
DROP TABLE IF EXISTS garmin.plan_garmin_diferencias;
DROP TABLE IF EXISTS garmin.plan_garmin_descargas;
DROP TABLE IF EXISTS garmin.plan_garmin_copia;
ALTER TABLE garmin.plan_sesiones DROP COLUMN IF EXISTS cancelada_en;
