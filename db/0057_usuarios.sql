-- Spec 0057: los datos pertenecen a un usuario con roles. Se aplica UNA vez sobre el esquema anterior,
-- dentro de una transacción que ya tenga puesto el nombre de usuario (no se escribe en el repositorio):
--   BEGIN; SELECT set_config('garmin.username', :nombre, true); <este fichero>; COMMIT;
-- Si ya está aplicada, falla al crear las tablas y no cambia nada.

CREATE TABLE garmin.users (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username TEXT NOT NULL UNIQUE CHECK (length(btrim(username)) >= 1),
    creado TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE garmin.roles (
    id SMALLINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name TEXT NOT NULL UNIQUE CHECK (name ~ '^ROLE_[A-Z_]+$')
);
CREATE TABLE garmin.users_roles (
    user_id BIGINT NOT NULL REFERENCES garmin.users (id) ON DELETE CASCADE,
    role_id SMALLINT NOT NULL REFERENCES garmin.roles (id),
    PRIMARY KEY (user_id, role_id)
);

INSERT INTO garmin.users (username) VALUES (btrim(current_setting('garmin.username')));
INSERT INTO garmin.roles (name) VALUES ('ROLE_USER'), ('ROLE_RUNNER');
INSERT INTO garmin.users_roles (user_id, role_id)
SELECT u.id, r.id FROM garmin.users u CROSS JOIN garmin.roles r;

-- La columna nace con el usuario como valor inicial y después se le quita: las filas quedan asignadas sin
-- actualizarlas (no salta el historial del plan ni cambia «actualizado») y ninguna escritura nueva se asigna sola.
DO $$
DECLARE
    usuario BIGINT := (SELECT id FROM garmin.users);
    tabla TEXT;
BEGIN
    FOREACH tabla IN ARRAY ARRAY['actividades', 'diario', 'pesos', 'metricas', 'cargas', 'notas', 'plan', 'plan_historial'] LOOP
        EXECUTE format('ALTER TABLE garmin.%I ADD COLUMN user_id BIGINT NOT NULL DEFAULT %s REFERENCES garmin.users (id)', tabla, usuario);
        EXECUTE format('ALTER TABLE garmin.%I ALTER COLUMN user_id DROP DEFAULT', tabla);
    END LOOP;
END
$$;

ALTER TABLE garmin.diario DROP CONSTRAINT diario_pkey, ADD PRIMARY KEY (user_id, fecha, tipo);
ALTER TABLE garmin.pesos DROP CONSTRAINT pesos_pkey, ADD PRIMARY KEY (user_id, fecha, origen);
ALTER TABLE garmin.metricas DROP CONSTRAINT metricas_pkey, ADD PRIMARY KEY (user_id, nombre);
ALTER TABLE garmin.plan DROP CONSTRAINT plan_pkey, ADD PRIMARY KEY (user_id, seccion, clave);
CREATE INDEX actividades_usuario_inicio ON garmin.actividades (user_id, inicio);
CREATE INDEX cargas_usuario ON garmin.cargas (user_id, fecha);
CREATE INDEX notas_usuario ON garmin.notas (user_id, fecha);
CREATE INDEX plan_historial_usuario ON garmin.plan_historial (user_id, cambiado);

CREATE OR REPLACE FUNCTION garmin.guardar_historial_plan() RETURNS trigger
LANGUAGE plpgsql SET search_path = '' AS $$
BEGIN
    INSERT INTO garmin.plan_historial (user_id, seccion, clave, datos, actualizado, operacion)
    VALUES (OLD.user_id, OLD.seccion, OLD.clave, OLD.datos, OLD.actualizado, TG_OP);
    RETURN NULL;
END
$$;

ALTER TABLE garmin.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.users_roles ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON ALL TABLES IN SCHEMA garmin FROM anon, authenticated;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA garmin FROM anon, authenticated;
REVOKE ALL ON FUNCTION garmin.guardar_historial_plan() FROM PUBLIC, anon, authenticated;
