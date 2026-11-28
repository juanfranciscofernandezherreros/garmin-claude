-- Esquema `garmin` del proyecto Supabase `garmin-claude` (spec 0040).
-- Idempotente. Sin políticas de RLS a propósito: la clave pública no lee ni escribe nada.

CREATE SCHEMA IF NOT EXISTS garmin;

-- Copia de las tablas de db/esquema.sql (las rellena el paso 1b de actualizar-dashboard)
CREATE TABLE IF NOT EXISTS garmin.actividades (
    id BIGINT PRIMARY KEY, inicio TIMESTAMP, tipo TEXT, nombre TEXT, distancia_m DOUBLE PRECISION,
    duracion_s DOUBLE PRECISION, fc_media DOUBLE PRECISION, calorias DOUBLE PRECISION,
    datos JSONB NOT NULL, detalle JSONB, actualizado TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS actividades_inicio ON garmin.actividades (inicio);
CREATE INDEX IF NOT EXISTS actividades_tipo ON garmin.actividades (tipo);

CREATE TABLE IF NOT EXISTS garmin.diario (
    fecha DATE NOT NULL, tipo TEXT NOT NULL, datos JSONB,
    actualizado TIMESTAMPTZ NOT NULL DEFAULT now(), PRIMARY KEY (fecha, tipo)
);

CREATE TABLE IF NOT EXISTS garmin.pesos (
    fecha DATE NOT NULL, origen TEXT NOT NULL CHECK (origen IN ('garmin', 'manual')),
    kg NUMERIC(5, 1) NOT NULL, actualizado TIMESTAMPTZ NOT NULL DEFAULT now(), PRIMARY KEY (fecha, origen)
);

CREATE TABLE IF NOT EXISTS garmin.metricas (
    nombre TEXT PRIMARY KEY, datos JSONB, actualizado TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS garmin.cargas (
    id SERIAL PRIMARY KEY, fecha TIMESTAMPTZ NOT NULL DEFAULT now(), filas JSONB NOT NULL, segundos NUMERIC(8, 2)
);

CREATE SEQUENCE IF NOT EXISTS garmin.notas_id_seq;
CREATE TABLE IF NOT EXISTS garmin.notas (
    id BIGINT PRIMARY KEY DEFAULT nextval('garmin.notas_id_seq'), fecha DATE NOT NULL,
    texto TEXT NOT NULL CHECK (length(texto) >= 1 AND length(texto) <= 2000),
    creada TIMESTAMPTZ NOT NULL DEFAULT now(), modificada TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS notas_fecha ON garmin.notas (fecha);
ALTER SEQUENCE garmin.notas_id_seq OWNED BY garmin.notas.id;

-- El plan de entrenamiento: fuente única (la lee y la escribe plan_bd.py)
CREATE TABLE IF NOT EXISTS garmin.plan (
    seccion TEXT NOT NULL, clave TEXT NOT NULL, datos JSONB NOT NULL,
    actualizado TIMESTAMPTZ NOT NULL DEFAULT now(), PRIMARY KEY (seccion, clave)
);

-- Valor anterior de cada fila del plan cambiada o borrada
CREATE TABLE IF NOT EXISTS garmin.plan_historial (
    id BIGSERIAL PRIMARY KEY, seccion TEXT NOT NULL, clave TEXT NOT NULL, datos JSONB NOT NULL,
    actualizado TIMESTAMPTZ NOT NULL, operacion TEXT NOT NULL, cambiado TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE OR REPLACE FUNCTION garmin.guardar_historial_plan() RETURNS trigger
LANGUAGE plpgsql SET search_path = '' AS $$
BEGIN
    INSERT INTO garmin.plan_historial (seccion, clave, datos, actualizado, operacion)
    VALUES (OLD.seccion, OLD.clave, OLD.datos, OLD.actualizado, TG_OP);
    RETURN NULL;
END
$$;

DROP TRIGGER IF EXISTS plan_historial ON garmin.plan;
CREATE TRIGGER plan_historial AFTER UPDATE OR DELETE ON garmin.plan
    FOR EACH ROW EXECUTE FUNCTION garmin.guardar_historial_plan();

ALTER TABLE garmin.actividades ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.diario ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.pesos ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.metricas ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.cargas ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.notas ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.plan ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.plan_historial ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON SCHEMA garmin FROM anon, authenticated;
REVOKE ALL ON ALL TABLES IN SCHEMA garmin FROM anon, authenticated;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA garmin FROM anon, authenticated;
REVOKE ALL ON FUNCTION garmin.guardar_historial_plan() FROM PUBLIC, anon, authenticated;
