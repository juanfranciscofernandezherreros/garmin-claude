-- Spec 0099: sesiones publicadas como parte duradera del plan. La lee y escribe app/repositories/entrenamientos_pdf.py
-- (y la lee training_plan.py). Idempotente. No toca garmin.plan ni garmin.publicaciones_pdf.
BEGIN;

CREATE TABLE IF NOT EXISTS garmin.plan_sesiones (
    id UUID NOT NULL,
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    clave UUID NOT NULL,            -- clave de publicación; sin clave ajena: sobrevive a la limpieza temporal
    origen_id UUID NOT NULL,        -- sesión importada de la que salió
    fecha DATE NOT NULL,
    contenido JSONB,                -- nombre, deporte y pasos confirmados; nulo solo en históricos incompletos
    estado TEXT NOT NULL CHECK (estado IN ('en_progreso', 'programado', 'creado_sin_programar',
                                           'resultado_desconocido', 'fallido')),
    fase TEXT NOT NULL CHECK (fase IN ('reservada', 'creando', 'creada', 'programando', 'resuelta')),
    garmin_id TEXT,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    actualizado TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, id),
    UNIQUE (user_id, clave),
    CHECK (estado NOT IN ('programado', 'creado_sin_programar') OR garmin_id IS NOT NULL)
);
CREATE UNIQUE INDEX IF NOT EXISTS plan_sesiones_origen ON garmin.plan_sesiones (user_id, origen_id)
    WHERE estado <> 'fallido';
CREATE INDEX IF NOT EXISTS plan_sesiones_fecha ON garmin.plan_sesiones (user_id, fecha, id);
ALTER TABLE garmin.plan_sesiones ENABLE ROW LEVEL SECURITY;

-- Históricos programados con fecha e identificador (FR-013): una fila por usuario y clave, sin inventar el contenido.
INSERT INTO garmin.plan_sesiones (id, user_id, clave, origen_id, fecha, contenido, estado, fase, garmin_id, creado_en)
SELECT gen_random_uuid(), p.user_id, p.idempotency_key, p.sesion_id, p.fecha_programada, NULL, 'programado',
       'resuelta', p.garmin_workout_id, p.creado_en
  FROM garmin.publicaciones_pdf p
 WHERE p.estado = 'programado' AND p.fecha_programada IS NOT NULL AND p.garmin_workout_id IS NOT NULL
ON CONFLICT DO NOTHING;

COMMIT;
