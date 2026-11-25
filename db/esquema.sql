-- Esquema de la base de datos del proyecto (spec 0031).
-- Idempotente: se aplica en el primer arranque del contenedor y en cada carga de cargar_bd.py.

-- Una fila por actividad de Garmin, con su JSON completo y el detalle (vueltas, zonas, series, clima)
CREATE TABLE IF NOT EXISTS actividades (
    id           BIGINT PRIMARY KEY,
    inicio       TIMESTAMP,
    tipo         TEXT,
    nombre       TEXT,
    distancia_m  DOUBLE PRECISION,
    duracion_s   DOUBLE PRECISION,
    fc_media     DOUBLE PRECISION,
    calorias     DOUBLE PRECISION,
    datos        JSONB NOT NULL,
    detalle      JSONB,
    actualizado  TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS actividades_inicio ON actividades (inicio);
CREATE INDEX IF NOT EXISTS actividades_tipo ON actividades (tipo);

-- Una fila por día y tipo de dato diario (stats, sleep, hrv, heart_rate, stress, body_battery,
-- spo2, respiration, steps, training_readiness)
CREATE TABLE IF NOT EXISTS diario (
    fecha        DATE NOT NULL,
    tipo         TEXT NOT NULL,
    datos        JSONB,
    actualizado  TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (fecha, tipo)
);

-- Pesajes: báscula de Garmin y apuntados a mano (data/weight/manual.json)
CREATE TABLE IF NOT EXISTS pesos (
    fecha        DATE NOT NULL,
    origen       TEXT NOT NULL CHECK (origen IN ('garmin', 'manual')),
    kg           NUMERIC(5, 1) NOT NULL,
    actualizado  TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (fecha, origen)
);

-- Métricas que Garmin da como un bloque: lactato, vo2max, predicciones, perfil, dispositivos
CREATE TABLE IF NOT EXISTS metricas (
    nombre       TEXT PRIMARY KEY,
    datos        JSONB,
    actualizado  TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Registro de cada carga de cargar_bd.py
CREATE TABLE IF NOT EXISTS cargas (
    id           SERIAL PRIMARY KEY,
    fecha        TIMESTAMPTZ NOT NULL DEFAULT now(),
    filas        JSONB NOT NULL,
    segundos     NUMERIC(8, 2)
);
