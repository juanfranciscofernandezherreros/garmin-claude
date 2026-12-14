-- Spec 0102: registro diario de seguimiento (sesión hecha, recuperación y fuerza). Idempotente.
CREATE TABLE IF NOT EXISTS garmin.seguimiento (
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    fecha DATE NOT NULL,
    datos JSONB NOT NULL,
    actualizado TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, fecha)
);
ALTER TABLE garmin.seguimiento ENABLE ROW LEVEL SECURITY;
