-- Spec 0100: copia local del calendario de Garmin, diferencias y operaciones de sincronización. Aditiva e idempotente:
-- no borra ni cambia datos. Leen y escriben estas tablas app/repositories/plan_garmin.py y sincronizacion_plan.py.
BEGIN;

-- Cancelación lógica de una sesión publicada: no se borra
ALTER TABLE garmin.plan_sesiones ADD COLUMN IF NOT EXISTS cancelada_en TIMESTAMPTZ;

CREATE TABLE IF NOT EXISTS garmin.plan_garmin_copia (
    id UUID NOT NULL,
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    identidad TEXT NOT NULL,        -- estable entre descargas: «w:<entrenamiento>:<fecha>» o «s:<entrada>»
    garmin_id TEXT,                 -- entrenamiento de Garmin; no se inventa
    programacion_id TEXT,           -- entrada del calendario
    fecha DATE NOT NULL,
    titulo TEXT NOT NULL,
    deporte TEXT NOT NULL CHECK (deporte IN ('carrera', 'otro')),
    pasos JSONB,                    -- nulo si Garmin no los entrega: no se reconstruyen
    estado_detalle TEXT NOT NULL CHECK (estado_detalle IN ('completo', 'incompleto')),
    presente BOOLEAN NOT NULL DEFAULT true,  -- false: desaparecida en la última descarga; no se borra
    consultada_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    actualizado TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, id),
    UNIQUE (user_id, identidad)
);
CREATE INDEX IF NOT EXISTS plan_garmin_copia_fecha ON garmin.plan_garmin_copia (user_id, fecha);

CREATE TABLE IF NOT EXISTS garmin.plan_garmin_descargas (
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    desde DATE NOT NULL,
    hasta DATE NOT NULL,
    consultada_en TIMESTAMPTZ,      -- última descarga válida
    sesiones INTEGER NOT NULL DEFAULT 0,
    incompletas INTEGER NOT NULL DEFAULT 0,
    correcta BOOLEAN NOT NULL,      -- cómo acabó el último intento
    ultimo_intento TIMESTAMPTZ NOT NULL DEFAULT now(),
    actualizado TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, desde, hasta),
    CHECK (hasta >= desde)
);

CREATE TABLE IF NOT EXISTS garmin.plan_garmin_diferencias (
    id UUID NOT NULL,
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    par TEXT NOT NULL,              -- la pareja comparada; estable entre comparaciones
    local_id UUID,
    copia_id UUID,
    tipo TEXT NOT NULL CHECK (tipo IN ('coincidente', 'solo_local', 'solo_garmin', 'modificada', 'cancelada',
                                       'posible_duplicado', 'conflicto')),
    motivo TEXT NOT NULL,
    decision TEXT CHECK (decision IN ('conservar_plan', 'conservar_garmin', 'conservar_ambas', 'cancelar')),
    sugerida TEXT,
    fecha DATE NOT NULL,
    huella_local TEXT,
    huella_garmin TEXT,
    base_local TEXT,                -- cómo estaba cada lado la última vez que coincidieron
    base_garmin TEXT,
    vigente BOOLEAN NOT NULL DEFAULT true,
    desde DATE NOT NULL,
    hasta DATE NOT NULL,
    comparada_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    actualizado TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, id),
    UNIQUE (user_id, par)
);
CREATE INDEX IF NOT EXISTS plan_garmin_diferencias_vigentes ON garmin.plan_garmin_diferencias (user_id, vigente, fecha);

CREATE TABLE IF NOT EXISTS garmin.plan_garmin_operaciones (
    id UUID NOT NULL,
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    diferencia_id UUID,
    par TEXT NOT NULL,
    accion TEXT NOT NULL CHECK (accion IN ('crear', 'actualizar', 'cancelar')),
    direccion TEXT NOT NULL CHECK (direccion IN ('a_garmin', 'a_plan')),
    estado TEXT NOT NULL CHECK (estado IN ('pendiente', 'confirmada', 'en_curso', 'aplicada', 'rechazada', 'error',
                                           'incierta', 'resuelta')),
    intento INTEGER NOT NULL DEFAULT 0,  -- ata las transiciones a quien las empezó
    fecha DATE NOT NULL,
    titulo TEXT NOT NULL,
    local_id UUID,
    copia_id UUID,
    garmin_id TEXT,                 -- si ya se creó en Garmin, un reintento solo lo programa
    huella_local TEXT,
    huella_garmin TEXT,
    resultado TEXT,                 -- mensaje fijo y resumido; nunca la respuesta de Garmin
    creada_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    confirmada_en TIMESTAMPTZ,
    actualizado TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, id)
);
-- Una misma operación no está en marcha ni sin resolver dos veces
CREATE UNIQUE INDEX IF NOT EXISTS plan_garmin_operaciones_abiertas
    ON garmin.plan_garmin_operaciones (user_id, par, accion, direccion)
    WHERE estado IN ('confirmada', 'en_curso', 'incierta');
CREATE INDEX IF NOT EXISTS plan_garmin_operaciones_usuario ON garmin.plan_garmin_operaciones (user_id, creada_en);

ALTER TABLE garmin.plan_garmin_copia ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.plan_garmin_descargas ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.plan_garmin_diferencias ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.plan_garmin_operaciones ENABLE ROW LEVEL SECURITY;

COMMIT;
