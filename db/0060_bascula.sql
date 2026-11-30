-- Spec 0060: mediciones de la báscula (composición corporal), una fila por usuario y día.
-- Idempotente. Sin políticas de RLS: la clave pública no lee ni escribe nada.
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
ALTER TABLE garmin.bascula ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON garmin.bascula FROM anon, authenticated;
