-- Esquema `garmin` del proyecto Supabase `garmin-claude` (spec 0040).
-- Idempotente. Sin políticas de RLS a propósito: la clave pública no lee ni escribe nada.

CREATE SCHEMA IF NOT EXISTS garmin;

-- Usuarios y roles (spec 0057). Cada fila de datos es de un usuario. Todavía no hay inicio de sesión y los roles
-- no dan ni quitan permisos. En una instalación nueva, crea después tu usuario con sus roles:
--   INSERT INTO garmin.users (username) VALUES ('tu-usuario');
--   INSERT INTO garmin.users_roles SELECT u.id, r.id FROM garmin.users u CROSS JOIN garmin.roles r WHERE u.username = 'tu-usuario';
-- Una base anterior a la spec 0057 no se actualiza con este fichero, sino con db/0057_usuarios.sql.
CREATE TABLE IF NOT EXISTS garmin.users (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username TEXT NOT NULL UNIQUE CHECK (length(btrim(username)) >= 1),
    creado TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS garmin.roles (
    id SMALLINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name TEXT NOT NULL UNIQUE CHECK (name ~ '^ROLE_[A-Z_]+$')
);
CREATE TABLE IF NOT EXISTS garmin.users_roles (
    user_id BIGINT NOT NULL REFERENCES garmin.users (id) ON DELETE CASCADE,
    role_id SMALLINT NOT NULL REFERENCES garmin.roles (id),
    PRIMARY KEY (user_id, role_id)
);
INSERT INTO garmin.roles (name) VALUES ('ROLE_USER'), ('ROLE_RUNNER') ON CONFLICT (name) DO NOTHING;

-- Copia de las tablas de db/esquema.sql (las rellena el paso 1b de actualizar-dashboard)
CREATE TABLE IF NOT EXISTS garmin.actividades (
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    id BIGINT PRIMARY KEY, inicio TIMESTAMP, tipo TEXT, nombre TEXT, distancia_m DOUBLE PRECISION,
    duracion_s DOUBLE PRECISION, fc_media DOUBLE PRECISION, calorias DOUBLE PRECISION,
    datos JSONB NOT NULL, detalle JSONB, actualizado TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS actividades_inicio ON garmin.actividades (inicio);
CREATE INDEX IF NOT EXISTS actividades_tipo ON garmin.actividades (tipo);
CREATE INDEX IF NOT EXISTS actividades_usuario_inicio ON garmin.actividades (user_id, inicio);

CREATE TABLE IF NOT EXISTS garmin.diario (
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    fecha DATE NOT NULL, tipo TEXT NOT NULL, datos JSONB,
    actualizado TIMESTAMPTZ NOT NULL DEFAULT now(), PRIMARY KEY (user_id, fecha, tipo)
);

CREATE TABLE IF NOT EXISTS garmin.pesos (
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    fecha DATE NOT NULL, origen TEXT NOT NULL CHECK (origen IN ('garmin', 'manual')),
    kg NUMERIC(5, 1) NOT NULL, actualizado TIMESTAMPTZ NOT NULL DEFAULT now(), PRIMARY KEY (user_id, fecha, origen)
);

-- Mediciones de la báscula (spec 0060)
CREATE TABLE IF NOT EXISTS garmin.bascula (
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    fecha DATE NOT NULL,
    peso NUMERIC(5, 2) CHECK (peso BETWEEN 30 AND 250),
    puntuacion SMALLINT CHECK (puntuacion BETWEEN 0 AND 100),
    grasa NUMERIC(4, 1) CHECK (grasa BETWEEN 2 AND 70),
    grasa_perder NUMERIC(4, 1) CHECK (grasa_perder BETWEEN -50 AND 100),
    agua NUMERIC(4, 1) CHECK (agua BETWEEN 20 AND 80),
    visceral NUMERIC(4, 1) CHECK (visceral BETWEEN 1 AND 60),
    osea NUMERIC(4, 2) CHECK (osea BETWEEN 0.5 AND 10),
    musculo NUMERIC(5, 2) CHECK (musculo BETWEEN 10 AND 150),
    proteina NUMERIC(4, 1) CHECK (proteina BETWEEN 5 AND 40),
    basal SMALLINT CHECK (basal BETWEEN 500 AND 5000),
    edad SMALLINT CHECK (edad BETWEEN 10 AND 120),
    actualizado TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, fecha)
);

CREATE TABLE IF NOT EXISTS garmin.metricas (
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    nombre TEXT NOT NULL, datos JSONB, actualizado TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, nombre)
);

CREATE TABLE IF NOT EXISTS garmin.cargas (
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    id SERIAL PRIMARY KEY, fecha TIMESTAMPTZ NOT NULL DEFAULT now(), filas JSONB NOT NULL, segundos NUMERIC(8, 2)
);
CREATE INDEX IF NOT EXISTS cargas_usuario ON garmin.cargas (user_id, fecha);

-- Pestaña Notas (spec 0042): las lee y escribe notas_local.py
CREATE TABLE IF NOT EXISTS garmin.notas (
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, fecha DATE NOT NULL,
    texto TEXT NOT NULL CHECK (length(btrim(texto)) >= 1 AND length(texto) <= 2000),
    creada TIMESTAMPTZ NOT NULL DEFAULT now(), modificada TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS notas_fecha ON garmin.notas (fecha);
CREATE INDEX IF NOT EXISTS notas_usuario ON garmin.notas (user_id, fecha);

-- Agenda de comidas (spec 0064): la lee y escribe notas_local.py
CREATE TABLE IF NOT EXISTS garmin.comidas (
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    fecha DATE NOT NULL,
    momento SMALLINT NOT NULL CHECK (momento BETWEEN 1 AND 6),
    texto TEXT NOT NULL CHECK (length(btrim(texto)) >= 1 AND length(texto) <= 2000),
    creada TIMESTAMPTZ NOT NULL DEFAULT now(),
    modificada TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS comidas_usuario ON garmin.comidas (user_id, fecha);

-- El plan de entrenamiento: fuente única (la lee y la escribe plan_bd.py)
CREATE TABLE IF NOT EXISTS garmin.plan (
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    seccion TEXT NOT NULL, clave TEXT NOT NULL, datos JSONB NOT NULL,
    actualizado TIMESTAMPTZ NOT NULL DEFAULT now(), PRIMARY KEY (user_id, seccion, clave)
);

-- Valor anterior de cada fila del plan cambiada o borrada
CREATE TABLE IF NOT EXISTS garmin.plan_historial (
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    id BIGSERIAL PRIMARY KEY, seccion TEXT NOT NULL, clave TEXT NOT NULL, datos JSONB NOT NULL,
    actualizado TIMESTAMPTZ NOT NULL, operacion TEXT NOT NULL, cambiado TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS plan_historial_usuario ON garmin.plan_historial (user_id, cambiado);

CREATE OR REPLACE FUNCTION garmin.guardar_historial_plan() RETURNS trigger
LANGUAGE plpgsql SET search_path = '' AS $$
BEGIN
    INSERT INTO garmin.plan_historial (user_id, seccion, clave, datos, actualizado, operacion)
    VALUES (OLD.user_id, OLD.seccion, OLD.clave, OLD.datos, OLD.actualizado, TG_OP);
    RETURN NULL;
END
$$;

DROP TRIGGER IF EXISTS plan_historial ON garmin.plan;
CREATE TRIGGER plan_historial AFTER UPDATE OR DELETE ON garmin.plan
    FOR EACH ROW EXECUTE FUNCTION garmin.guardar_historial_plan();

ALTER TABLE garmin.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.users_roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.actividades ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.diario ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.pesos ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.bascula ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.metricas ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.cargas ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.notas ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.comidas ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.plan ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.plan_historial ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON SCHEMA garmin FROM anon, authenticated;
REVOKE ALL ON ALL TABLES IN SCHEMA garmin FROM anon, authenticated;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA garmin FROM anon, authenticated;
REVOKE ALL ON FUNCTION garmin.guardar_historial_plan() FROM PUBLIC, anon, authenticated;
