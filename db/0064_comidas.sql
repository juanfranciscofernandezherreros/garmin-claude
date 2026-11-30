-- Spec 0064: agenda de comidas del día. La lee y escribe notas_local.py.
-- Idempotente. Sin políticas de RLS: la clave pública no lee ni escribe nada.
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
ALTER TABLE garmin.comidas ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON garmin.comidas FROM anon, authenticated;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA garmin FROM anon, authenticated;
