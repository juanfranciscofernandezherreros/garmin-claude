-- Spec 0100, FR-008: lo cancelado se borra de verdad (antes solo se marcaba). NO SE PUEDE DESHACER: copia antes.
-- Se puede repetir. No toca Garmin.
DELETE FROM garmin.plan_garmin_copia c USING garmin.plan_sesiones s
 WHERE s.cancelada_en IS NOT NULL AND c.user_id = s.user_id AND c.garmin_id = s.garmin_id AND NOT c.presente;
DELETE FROM garmin.plan_sesiones WHERE cancelada_en IS NOT NULL;
