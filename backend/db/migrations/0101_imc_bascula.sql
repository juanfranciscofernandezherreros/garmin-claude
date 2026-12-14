-- Spec 0101: el IMC que da la báscula, opcional. Idempotente; las mediciones anteriores quedan sin él.
ALTER TABLE garmin.bascula ADD COLUMN IF NOT EXISTS imc NUMERIC(4, 1) CHECK (imc BETWEEN 10 AND 80);
