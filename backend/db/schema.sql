-- Esquema `garmin` de la base PostgreSQL local (specs 0040 y 0091).
-- Idempotente: se puede volver a aplicar sobre una base con datos; no borra ni recrea tablas (ver README.md).

CREATE SCHEMA IF NOT EXISTS garmin;

-- Usuarios y roles (spec 0057). Cada fila de datos es de un usuario. Todavía no hay inicio de sesión y los roles
-- no dan ni quitan permisos. En una instalación nueva, crea después tu usuario con sus roles:
--   INSERT INTO garmin.users (username) VALUES ('tu-usuario');
--   INSERT INTO garmin.users_roles SELECT u.id, r.id FROM garmin.users u CROSS JOIN garmin.roles r WHERE u.username = 'tu-usuario';
-- Una base anterior a la spec 0057 no se actualiza con este fichero, sino con migrations/0057_usuarios.sql.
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

-- Datos importados de Garmin Connect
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
    imc NUMERIC(4, 1) CHECK (imc BETWEEN 10 AND 80),
    actualizado TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, fecha)
);
-- IMC (spec 0101): para una base anterior; ver migrations/0101_imc_bascula.sql
ALTER TABLE garmin.bascula ADD COLUMN IF NOT EXISTS imc NUMERIC(4, 1) CHECK (imc BETWEEN 10 AND 80);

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

-- Pestaña Notas (spec 0042): las lee y escribe app/repositories/notas.py
CREATE TABLE IF NOT EXISTS garmin.notas (
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, fecha DATE NOT NULL,
    texto TEXT NOT NULL CHECK (length(btrim(texto)) >= 1 AND length(texto) <= 2000),
    creada TIMESTAMPTZ NOT NULL DEFAULT now(), modificada TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS notas_fecha ON garmin.notas (fecha);
CREATE INDEX IF NOT EXISTS notas_usuario ON garmin.notas (user_id, fecha);

-- Agenda de comidas (spec 0064): la lee y escribe app/repositories/comidas.py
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

-- Importar el PDF mensual (spec 0098): la interpretación estructurada, nunca el PDF ni su texto completo. Las lee y
-- escribe app/repositories/entrenamientos_pdf.py. Importaciones y sesiones caducan a las 24 horas; el estado de cada
-- publicación se guarda 180 días y no depende de la sesión (no lleva clave ajena a ella) para sobrevivir a su caducidad.
CREATE TABLE IF NOT EXISTS garmin.importaciones_pdf (
    id UUID PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    creada_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    expira_en TIMESTAMPTZ NOT NULL,
    estado TEXT NOT NULL CHECK (estado IN ('lista', 'sin_sesiones', 'expirada')),
    UNIQUE (id, user_id),
    CHECK (expira_en > creada_en)
);
CREATE INDEX IF NOT EXISTS importaciones_pdf_usuario ON garmin.importaciones_pdf (user_id, expira_en);

CREATE TABLE IF NOT EXISTS garmin.sesiones_pdf (
    id UUID PRIMARY KEY,
    importacion_id UUID NOT NULL,
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    posicion INTEGER NOT NULL CHECK (posicion >= 0),
    fecha DATE,
    deporte TEXT NOT NULL CHECK (deporte IN ('carrera', 'otro')),
    pagina_origen INTEGER NOT NULL CHECK (pagina_origen >= 1),
    fila_calendario INTEGER NOT NULL CHECK (fila_calendario >= 1),
    columna_dia TEXT NOT NULL CHECK (columna_dia IN ('L', 'M', 'X', 'J', 'V', 'S', 'D')),
    nombre TEXT NOT NULL CHECK (length(btrim(nombre)) >= 1 AND length(nombre) <= 120),
    pasos JSONB NOT NULL,
    evidencias JSONB NOT NULL,
    avisos JSONB NOT NULL,
    publicable BOOLEAN NOT NULL,
    FOREIGN KEY (importacion_id, user_id) REFERENCES garmin.importaciones_pdf (id, user_id) ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS sesiones_pdf_usuario ON garmin.sesiones_pdf (user_id, importacion_id, posicion);

CREATE TABLE IF NOT EXISTS garmin.publicaciones_pdf (
    idempotency_key UUID NOT NULL,
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    sesion_id UUID NOT NULL,
    estado TEXT NOT NULL CHECK (estado IN ('en_progreso', 'programado', 'creado_sin_programar',
                                           'resultado_desconocido', 'fallido')),
    garmin_workout_id TEXT,
    fecha_programada DATE,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    actualizado_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, idempotency_key)
);
-- Una sesión no se sube dos veces: solo una publicación que falló del todo deja repetirla con otra clave
CREATE UNIQUE INDEX IF NOT EXISTS publicaciones_pdf_sesion ON garmin.publicaciones_pdf (user_id, sesion_id)
    WHERE estado <> 'fallido';

-- El plan de entrenamiento: fuente única (la lee y la escribe app/repositories/training_plan.py)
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

-- Detalle compacto de cada actividad (spec 0096, P37): solo las claves y las columnas de las series que lee el cálculo.
-- Se rellena solo (disparador) cada vez que se escribe `detalle`; la lectura del dashboard usa esta columna y no tiene
-- que recortar el JSON de Garmin en cada lectura en frío. El cuerpo de la función es la misma expresión que
-- `PROYECCION_DETALLE` de backend/app/repositories/garmin_data.py (una prueba comprueba que coinciden).
ALTER TABLE garmin.actividades ADD COLUMN IF NOT EXISTS detalle_compacto JSONB;

-- Sesiones publicadas desde Entrenamientos (spec 0099): el plan duradero, aparte del plan base y de la limpieza de las
-- tablas del PDF. El paso de las publicaciones anteriores está en migrations/0099_plan_sesiones.sql.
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
    intento INTEGER NOT NULL DEFAULT 0,  -- sube con cada reintento; ata las transiciones a quien las empezó
    huella TEXT,                    -- deporte y pasos normalizados; no se expone
    creado_en TIMESTAMPTZ NOT NULL DEFAULT now(),
    actualizado TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, id),
    UNIQUE (user_id, clave),
    CHECK (estado NOT IN ('programado', 'creado_sin_programar') OR garmin_id IS NOT NULL)
);
CREATE UNIQUE INDEX IF NOT EXISTS plan_sesiones_origen ON garmin.plan_sesiones (user_id, origen_id)
    WHERE estado <> 'fallido';
CREATE INDEX IF NOT EXISTS plan_sesiones_fecha ON garmin.plan_sesiones (user_id, fecha, id);
-- La misma sesión no se sube dos veces (FR-005): solo un fallo seguro libera la fecha y el contenido
ALTER TABLE garmin.plan_sesiones ADD COLUMN IF NOT EXISTS intento INTEGER NOT NULL DEFAULT 0;
ALTER TABLE garmin.plan_sesiones ADD COLUMN IF NOT EXISTS huella TEXT;
CREATE UNIQUE INDEX IF NOT EXISTS plan_sesiones_contenido ON garmin.plan_sesiones (user_id, fecha, huella)
    WHERE estado <> 'fallido' AND huella IS NOT NULL;

-- Sincronizar el plan con Garmin (spec 0100); el paso de una base con datos está en migrations/0100_plan_garmin.sql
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

CREATE OR REPLACE FUNCTION garmin.compactar_detalle(d JSONB) RETURNS JSONB
    LANGUAGE sql IMMUTABLE AS $$
SELECT CASE WHEN jsonb_typeof(d) = 'object' THEN (SELECT coalesce(jsonb_object_agg(k, CASE WHEN k = 'series' AND jsonb_typeof(v) = 'object' THEN (
  WITH cols AS (
    SELECT w.k, w.pos, (SELECT (d.x ->> 'metricsIndex')::int
                          FROM jsonb_array_elements(CASE WHEN jsonb_typeof(v -> 'metricDescriptors') = 'array'
                                                         THEN v -> 'metricDescriptors' ELSE '[]'::jsonb END) WITH ORDINALITY d(x, o)
                         WHERE d.x ->> 'key' = w.k AND d.x ->> 'metricsIndex' ~ '^[0-9]{1,6}$' ORDER BY d.o DESC LIMIT 1) AS idx
      FROM (VALUES ('sumDuration', 0), ('directHeartRate', 1), ('directSpeed', 2), ('directElevation', 3), ('directRunCadence', 4), ('directPower', 5)) w(k, pos)),
  usadas AS (SELECT k, idx, row_number() OVER (ORDER BY pos) - 1 AS nuevo FROM cols WHERE idx IS NOT NULL)
  SELECT jsonb_build_object(
    'metricDescriptors', coalesce((SELECT jsonb_agg(jsonb_build_object('key', usadas.k, 'metricsIndex', usadas.nuevo) ORDER BY usadas.nuevo)
                                     FROM usadas), '[]'::jsonb),
    'activityDetailMetrics', coalesce((SELECT jsonb_agg(jsonb_build_object('metrics', (
         SELECT coalesce(jsonb_agg(CASE WHEN jsonb_typeof(s.x -> 'metrics') = 'array' THEN (s.x -> 'metrics') -> usadas.idx END
                                   ORDER BY usadas.nuevo), '[]'::jsonb) FROM usadas)) ORDER BY s.o)
         FROM jsonb_array_elements(CASE WHEN jsonb_typeof(v -> 'activityDetailMetrics') = 'array'
                                        THEN v -> 'activityDetailMetrics' ELSE '[]'::jsonb END) WITH ORDINALITY s(x, o)), '[]'::jsonb))
  ) ELSE v END), '{}'::jsonb) FROM jsonb_each(d) AS e(k, v) WHERE k IN ('splits', 'hr_zones', 'weather', 'series', 'exercise_sets')) ELSE d END
$$;

CREATE OR REPLACE FUNCTION garmin.actualizar_detalle_compacto() RETURNS trigger
    LANGUAGE plpgsql AS $$
BEGIN
    NEW.detalle_compacto := CASE WHEN NEW.detalle IS NULL THEN NULL ELSE garmin.compactar_detalle(NEW.detalle) END;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS actividades_detalle_compacto ON garmin.actividades;
CREATE TRIGGER actividades_detalle_compacto BEFORE INSERT OR UPDATE OF detalle ON garmin.actividades
    FOR EACH ROW EXECUTE FUNCTION garmin.actualizar_detalle_compacto();

-- Relleno de las filas anteriores a la columna (no cambia `actualizado`; si ya está hecho, no toca nada)
UPDATE garmin.actividades SET detalle = detalle WHERE detalle IS NOT NULL AND detalle_compacto IS NULL;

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
ALTER TABLE garmin.importaciones_pdf ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.sesiones_pdf ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.publicaciones_pdf ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.plan_sesiones ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.plan_garmin_copia ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.plan_garmin_descargas ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.plan_garmin_diferencias ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.plan_garmin_operaciones ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON SCHEMA garmin FROM PUBLIC;
REVOKE ALL ON FUNCTION garmin.guardar_historial_plan() FROM PUBLIC;
REVOKE ALL ON FUNCTION garmin.actualizar_detalle_compacto() FROM PUBLIC;
