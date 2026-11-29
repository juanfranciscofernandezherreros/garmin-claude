-- Vuelve al esquema anterior a la spec 0057. Solo con un único usuario: con dos se mezclarían sus datos.
-- Ejecutar dentro de una transacción, junto con el código anterior.
DO $$
BEGIN
    IF (SELECT count(*) FROM garmin.users) > 1 THEN
        RAISE EXCEPTION 'hay más de un usuario: no se puede deshacer sin mezclar sus datos';
    END IF;
END
$$;

CREATE OR REPLACE FUNCTION garmin.guardar_historial_plan() RETURNS trigger
LANGUAGE plpgsql SET search_path = '' AS $$
BEGIN
    INSERT INTO garmin.plan_historial (seccion, clave, datos, actualizado, operacion)
    VALUES (OLD.seccion, OLD.clave, OLD.datos, OLD.actualizado, TG_OP);
    RETURN NULL;
END
$$;

ALTER TABLE garmin.diario DROP CONSTRAINT diario_pkey, ADD PRIMARY KEY (fecha, tipo);
ALTER TABLE garmin.pesos DROP CONSTRAINT pesos_pkey, ADD PRIMARY KEY (fecha, origen);
ALTER TABLE garmin.metricas DROP CONSTRAINT metricas_pkey, ADD PRIMARY KEY (nombre);
ALTER TABLE garmin.plan DROP CONSTRAINT plan_pkey, ADD PRIMARY KEY (seccion, clave);

-- Al quitar la columna se van también su clave ajena y sus índices
ALTER TABLE garmin.actividades DROP COLUMN user_id;
ALTER TABLE garmin.diario DROP COLUMN user_id;
ALTER TABLE garmin.pesos DROP COLUMN user_id;
ALTER TABLE garmin.metricas DROP COLUMN user_id;
ALTER TABLE garmin.cargas DROP COLUMN user_id;
ALTER TABLE garmin.notas DROP COLUMN user_id;
ALTER TABLE garmin.plan DROP COLUMN user_id;
ALTER TABLE garmin.plan_historial DROP COLUMN user_id;

DROP TABLE garmin.users_roles, garmin.roles, garmin.users;
