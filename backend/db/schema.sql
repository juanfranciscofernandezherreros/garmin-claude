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
    id BIGINT NOT NULL, inicio TIMESTAMP, tipo TEXT, nombre TEXT, distancia_m DOUBLE PRECISION,
    duracion_s DOUBLE PRECISION, fc_media DOUBLE PRECISION, calorias DOUBLE PRECISION,
    datos JSONB NOT NULL, detalle JSONB, actualizado TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, id)  -- spec 0106: el id es el de Garmin y dos cuentas pueden coincidir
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

-- Seguimiento diario (spec 0102): lo lee y escribe app/repositories/seguimiento.py
CREATE TABLE IF NOT EXISTS garmin.seguimiento (
    user_id BIGINT NOT NULL REFERENCES garmin.users (id),
    fecha DATE NOT NULL,
    datos JSONB NOT NULL,
    actualizado TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (user_id, fecha)
);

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


-- Spec 0106: una base anterior se actualiza con migrations/0106_multiusuario.sql, no con este fichero (cambia la clave
-- de las actividades y vincula al propietario con sus comprobaciones).
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_constraint c JOIN pg_attribute a ON a.attrelid = c.conrelid
                WHERE c.conname = 'actividades_pkey' AND c.conrelid = 'garmin.actividades'::regclass
                  AND c.conkey = ARRAY[a.attnum] AND a.attname = 'id') THEN
        RAISE EXCEPTION 'base anterior a la spec 0106: aplica antes backend/db/migrations/0106_multiusuario.sql';
    END IF;
END
$$;

-- >>> 0106 común (idéntico en backend/db/schema.sql, backend/db/migrations/0106_multiusuario.sql y en la migración
-- de Amplify; lo vigila backend/tests/integration/test_migracion_0106.py)
-- Acceso multiusuario (spec 0106). Identidad verificada, perfil, privacidad, borrador de plan, supresiones y control de
-- admisión y cuotas. Ningún dato de entrenamiento se siembra al dar de alta. El rol de ejecución garmin_runtime no es
-- dueño ni BYPASSRLS: solo ve las filas del usuario que fija cada transacción (set_config('garmin.usuario', id, true)).
INSERT INTO garmin.roles (name) VALUES ('ROLE_OWNER') ON CONFLICT (name) DO NOTHING;

CREATE TABLE IF NOT EXISTS garmin.identidades (
    user_id BIGINT PRIMARY KEY REFERENCES garmin.users (id) ON DELETE CASCADE,
    auth_subject TEXT NOT NULL UNIQUE CHECK (auth_subject ~ '^[A-Za-z0-9_-]{1,255}$'),
    estado TEXT NOT NULL DEFAULT 'activo' CHECK (estado IN ('activo', 'suspendido', 'borrando')),
    creado TIMESTAMPTZ NOT NULL DEFAULT now(),
    actualizado TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS garmin.perfil_cuenta (
    user_id BIGINT PRIMARY KEY REFERENCES garmin.users (id) ON DELETE CASCADE,
    nombre_visible TEXT CHECK (nombre_visible IS NULL OR (length(btrim(nombre_visible)) BETWEEN 1 AND 80)),
    preferencias JSONB NOT NULL DEFAULT '{}'::jsonb
        CHECK (jsonb_typeof(preferencias) = 'object' AND pg_column_size(preferencias) <= 4096),
    creado TIMESTAMPTZ NOT NULL DEFAULT now(),
    actualizado TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Registro mínimo y revocable: cada aceptación o retirada es una fila; vale la última de cada finalidad
CREATE TABLE IF NOT EXISTS garmin.privacidad_cuenta (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES garmin.users (id) ON DELETE CASCADE,
    version_aviso TEXT NOT NULL CHECK (version_aviso ~ '^[0-9A-Za-z._-]{1,32}$'),
    accion TEXT NOT NULL CHECK (accion IN ('aceptacion', 'retirada')),
    finalidad TEXT NOT NULL CHECK (finalidad IN ('cuenta', 'salud')),
    fecha TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS privacidad_cuenta_usuario ON garmin.privacidad_cuenta (user_id, finalidad, fecha);

-- Borrador opcional del plan propio: nunca se crea con el plan de otro usuario
CREATE TABLE IF NOT EXISTS garmin.plan_borradores (
    user_id BIGINT PRIMARY KEY REFERENCES garmin.users (id) ON DELETE CASCADE,
    contenido JSONB NOT NULL DEFAULT '{}'::jsonb
        CHECK (jsonb_typeof(contenido) = 'object' AND pg_column_size(contenido) <= 262144),
    version INTEGER NOT NULL DEFAULT 1 CHECK (version >= 1),
    creado TIMESTAMPTZ NOT NULL DEFAULT now(),
    actualizado TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Marca de supresión sin correo, salud ni token: evita reabrir una cuenta borrada tras restaurar una copia
CREATE TABLE IF NOT EXISTS garmin.supresiones (
    id_opaco TEXT PRIMARY KEY CHECK (id_opaco ~ '^[0-9a-f]{64}$'),
    estado TEXT NOT NULL CHECK (estado IN ('pendiente', 'datos_eliminados', 'proveedor_eliminado', 'completada')),
    creada TIMESTAMPTZ NOT NULL DEFAULT now(),
    actualizada TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Interruptor de altas (apagado por defecto) y límites, en una sola fila
CREATE TABLE IF NOT EXISTS garmin.admision_cuenta (
    unica BOOLEAN PRIMARY KEY DEFAULT true CHECK (unica),
    interruptor BOOLEAN NOT NULL DEFAULT false,
    version INTEGER NOT NULL DEFAULT 1 CHECK (version >= 1),
    -- Topes propuestos en costes.md. Operaciones públicas cerradas y sin evidencia de coste: hasta que el propietario
    -- acredite el saldo (evidencia_hasta) y lo autorice, ninguna cuenta ordinaria invoca la Lambda.
    limites JSONB NOT NULL DEFAULT '{"cuentas": 10, "operaciones_publicas": false, "invocaciones_mes": 4000,
        "invocaciones_usuario_mes": 400, "por_minuto_usuario": 10, "en_curso_usuario": 2, "en_curso_global": 4,
        "correos_dia": 20, "intentos_15min": 5}'::jsonb CHECK (jsonb_typeof(limites) = 'object'),
    sal TEXT NOT NULL DEFAULT md5(random()::text || clock_timestamp()::text),
    actualizado TIMESTAMPTZ NOT NULL DEFAULT now()
);
INSERT INTO garmin.admision_cuenta (unica) VALUES (true) ON CONFLICT (unica) DO NOTHING;

-- Contadores por clave opaca (hash con sal; nunca correo ni IP), unidad y periodo UTC. Reserva antes de consumir.
CREATE TABLE IF NOT EXISTS garmin.cuotas_uso (
    clave_opaca TEXT NOT NULL CHECK (clave_opaca ~ '^(global|[0-9a-f]{64})$'),
    unidad TEXT NOT NULL CHECK (unidad ~ '^[a-z0-9_]{1,32}$'),
    periodo_utc TEXT NOT NULL CHECK (periodo_utc ~ '^(D[0-9]{4}-[0-9]{2}-[0-9]{2}|M[0-9]{4}-[0-9]{2})$'),
    contador INTEGER NOT NULL DEFAULT 0 CHECK (contador >= 0),
    reservado INTEGER NOT NULL DEFAULT 0 CHECK (reservado >= 0),
    caducidad TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (clave_opaca, unidad, periodo_utc)
);
CREATE INDEX IF NOT EXISTS cuotas_uso_caducidad ON garmin.cuotas_uso (caducidad);

-- Usuario de la transacción: nulo si no se ha fijado (entonces el rol de ejecución no ve ni escribe nada)
CREATE OR REPLACE FUNCTION garmin.usuario_contexto() RETURNS BIGINT
    LANGUAGE sql STABLE SET search_path = '' AS $$
SELECT CASE WHEN current_setting('garmin.usuario', true) ~ '^[1-9][0-9]{0,18}$'
            THEN current_setting('garmin.usuario', true)::bigint END
$$;

-- Ninguna fila cambia de usuario (spec 0106, FR-004)
CREATE OR REPLACE FUNCTION garmin.user_id_inmutable() RETURNS trigger
    LANGUAGE plpgsql SET search_path = '' AS $$
BEGIN
    IF NEW.user_id IS DISTINCT FROM OLD.user_id THEN
        RAISE EXCEPTION 'no se puede cambiar el usuario de una fila' USING ERRCODE = '42501';
    END IF;
    RETURN NEW;
END
$$;

-- Una sesión publicada o planificada solo puede salir de una sesión importada del mismo usuario. No hay clave ajena:
-- las sesiones del PDF caducan y las publicaciones históricas tienen que seguir valiendo.
CREATE OR REPLACE FUNCTION garmin.sesion_del_mismo_usuario() RETURNS trigger
    LANGUAGE plpgsql SECURITY DEFINER SET search_path = '' AS $$
DECLARE
    origen UUID;
BEGIN
    IF TG_TABLE_NAME = 'publicaciones_pdf' THEN
        origen := NEW.sesion_id;
    ELSE
        origen := NEW.origen_id;
    END IF;
    IF EXISTS (SELECT 1 FROM garmin.sesiones_pdf s WHERE s.id = origen AND s.user_id <> NEW.user_id) THEN
        RAISE EXCEPTION 'la sesión no es de este usuario' USING ERRCODE = '42501';
    END IF;
    RETURN NEW;
END
$$;

DO $$
DECLARE
    tabla TEXT;
BEGIN
    FOREACH tabla IN ARRAY ARRAY['actividades', 'diario', 'pesos', 'bascula', 'metricas', 'cargas', 'notas', 'comidas',
                                 'seguimiento', 'importaciones_pdf', 'sesiones_pdf', 'publicaciones_pdf', 'plan',
                                 'plan_historial', 'plan_sesiones', 'identidades', 'perfil_cuenta', 'privacidad_cuenta',
                                 'plan_borradores'] LOOP
        EXECUTE format('DROP TRIGGER IF EXISTS %I ON garmin.%I', tabla || '_user_id_inmutable', tabla);
        EXECUTE format('CREATE TRIGGER %I BEFORE UPDATE OF user_id ON garmin.%I FOR EACH ROW '
                       'EXECUTE FUNCTION garmin.user_id_inmutable()', tabla || '_user_id_inmutable', tabla);
    END LOOP;
END
$$;
DROP TRIGGER IF EXISTS publicaciones_pdf_mismo_usuario ON garmin.publicaciones_pdf;
CREATE TRIGGER publicaciones_pdf_mismo_usuario BEFORE INSERT OR UPDATE OF sesion_id ON garmin.publicaciones_pdf
    FOR EACH ROW EXECUTE FUNCTION garmin.sesion_del_mismo_usuario();
DROP TRIGGER IF EXISTS plan_sesiones_mismo_usuario ON garmin.plan_sesiones;
CREATE TRIGGER plan_sesiones_mismo_usuario BEFORE INSERT OR UPDATE OF origen_id ON garmin.plan_sesiones
    FOR EACH ROW EXECUTE FUNCTION garmin.sesion_del_mismo_usuario();

-- El historial del plan no se regenera mientras se borra una cuenta (FR-014)
CREATE OR REPLACE FUNCTION garmin.guardar_historial_plan() RETURNS trigger
LANGUAGE plpgsql SET search_path = '' AS $$
BEGIN
    IF EXISTS (SELECT 1 FROM garmin.identidades i WHERE i.user_id = OLD.user_id AND i.estado = 'borrando') THEN
        RETURN NULL;
    END IF;
    INSERT INTO garmin.plan_historial (user_id, seccion, clave, datos, actualizado, operacion)
    VALUES (OLD.user_id, OLD.seccion, OLD.clave, OLD.datos, OLD.actualizado, TG_OP);
    RETURN NULL;
END
$$;

-- Un solo propietario: ROLE_OWNER no se puede dar a una segunda cuenta (ni desde el registro)
CREATE OR REPLACE FUNCTION garmin.un_solo_propietario() RETURNS trigger
    LANGUAGE plpgsql SET search_path = '' AS $$
BEGIN
    IF NEW.role_id = (SELECT id FROM garmin.roles WHERE name = 'ROLE_OWNER') THEN
        PERFORM pg_advisory_xact_lock(1060001);
        IF EXISTS (SELECT 1 FROM garmin.users_roles ur WHERE ur.role_id = NEW.role_id AND ur.user_id <> NEW.user_id) THEN
            RAISE EXCEPTION 'ya hay una cuenta propietaria' USING ERRCODE = '23505';
        END IF;
    END IF;
    RETURN NEW;
END
$$;
DROP TRIGGER IF EXISTS users_roles_un_solo_propietario ON garmin.users_roles;
CREATE TRIGGER users_roles_un_solo_propietario BEFORE INSERT OR UPDATE ON garmin.users_roles
    FOR EACH ROW EXECUTE FUNCTION garmin.un_solo_propietario();

-- Roles de base (spec 0106, D03): de clúster, así que se crean solo si faltan. Ninguno puede iniciar sesión.
-- En Amplify, amplify_admin no puede crear roles ni cambiar de rol: allí no se crean, las sentencias que los nombran
-- se saltan y el aislamiento queda en los filtros por user_id del código (las conexiones no hacen SET ROLE).
DO $$
DECLARE
    puede BOOLEAN := (SELECT rolsuper OR rolcreaterole FROM pg_roles WHERE rolname = current_user);
BEGIN
    IF puede AND NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'garmin_runtime') THEN
        CREATE ROLE garmin_runtime NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
    END IF;
    IF puede AND NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'garmin_puente') THEN
        CREATE ROLE garmin_puente NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
    END IF;
    -- Quien aplica el esquema (postgres en local) tiene que poder asumirlos con SET ROLE
    IF to_regrole('garmin_runtime') IS NOT NULL AND to_regrole('garmin_puente') IS NOT NULL AND NOT (pg_has_role(current_user, 'garmin_runtime', 'MEMBER')
                   AND pg_has_role(current_user, 'garmin_puente', 'MEMBER')) THEN
        BEGIN
            EXECUTE format('GRANT garmin_runtime, garmin_puente TO %I', current_user);
        EXCEPTION WHEN insufficient_privilege THEN
            RAISE NOTICE '0106: % no puede asumir los roles de base', current_user;
        END;
    END IF;
END
$$;

-- Sin acceso de la API de datos de Amplify ni de PUBLIC al esquema privado
DO $$
DECLARE
    rol TEXT;
BEGIN
    FOREACH rol IN ARRAY ARRAY['anon', 'authenticated'] LOOP
        IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = rol) THEN
            EXECUTE format('REVOKE ALL ON SCHEMA garmin FROM %I', rol);
            EXECUTE format('REVOKE ALL ON ALL TABLES IN SCHEMA garmin FROM %I', rol);
            EXECUTE format('REVOKE ALL ON ALL SEQUENCES IN SCHEMA garmin FROM %I', rol);
            EXECUTE format('REVOKE ALL ON ALL FUNCTIONS IN SCHEMA garmin FROM %I', rol);
            EXECUTE format('ALTER DEFAULT PRIVILEGES IN SCHEMA garmin REVOKE ALL ON TABLES FROM %I', rol);
            EXECUTE format('ALTER DEFAULT PRIVILEGES IN SCHEMA garmin REVOKE ALL ON SEQUENCES FROM %I', rol);
            EXECUTE format('ALTER DEFAULT PRIVILEGES IN SCHEMA garmin REVOKE ALL ON FUNCTIONS FROM %I', rol);
        END IF;
    END LOOP;
END
$$;
REVOKE ALL ON SCHEMA garmin FROM PUBLIC;
REVOKE ALL ON ALL TABLES IN SCHEMA garmin FROM PUBLIC;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA garmin FROM PUBLIC;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA garmin FROM PUBLIC;
ALTER DEFAULT PRIVILEGES IN SCHEMA garmin REVOKE ALL ON FUNCTIONS FROM PUBLIC;

-- Permisos mínimos del rol de ejecución: datos propios por RLS, sin DDL, TRUNCATE ni tablas de control
-- Solo si existen los roles: en Amplify amplify_admin no puede crearlos (ver los roles de base)
DO $$
BEGIN
    IF to_regrole('garmin_runtime') IS NOT NULL AND to_regrole('garmin_puente') IS NOT NULL THEN
        GRANT USAGE ON SCHEMA garmin TO garmin_runtime, garmin_puente;
        GRANT SELECT ON garmin.users, garmin.roles, garmin.users_roles, garmin.identidades TO garmin_runtime;
        GRANT SELECT, INSERT, UPDATE, DELETE ON garmin.actividades, garmin.diario, garmin.pesos, garmin.bascula,
            garmin.metricas, garmin.cargas, garmin.notas, garmin.comidas, garmin.seguimiento, garmin.importaciones_pdf,
            garmin.sesiones_pdf, garmin.publicaciones_pdf, garmin.plan, garmin.plan_historial, garmin.plan_sesiones,
            garmin.perfil_cuenta, garmin.privacidad_cuenta, garmin.plan_borradores TO garmin_runtime;
        GRANT USAGE ON ALL SEQUENCES IN SCHEMA garmin TO garmin_runtime;
        GRANT EXECUTE ON FUNCTION garmin.usuario_contexto(), garmin.compactar_detalle(JSONB) TO garmin_runtime;
    END IF;
END
$$;

DO $$
DECLARE
    tabla TEXT;
BEGIN
    FOREACH tabla IN ARRAY ARRAY['actividades', 'diario', 'pesos', 'bascula', 'metricas', 'cargas', 'notas', 'comidas',
                                 'seguimiento', 'importaciones_pdf', 'sesiones_pdf', 'publicaciones_pdf', 'plan',
                                 'plan_historial', 'plan_sesiones', 'perfil_cuenta', 'privacidad_cuenta',
                                 'plan_borradores', 'identidades', 'supresiones', 'admision_cuenta', 'cuotas_uso'] LOOP
        EXECUTE format('ALTER TABLE garmin.%I ENABLE ROW LEVEL SECURITY', tabla);
    END LOOP;
    FOREACH tabla IN ARRAY ARRAY['actividades', 'diario', 'pesos', 'bascula', 'metricas', 'cargas', 'notas', 'comidas',
                                 'seguimiento', 'importaciones_pdf', 'sesiones_pdf', 'publicaciones_pdf', 'plan',
                                 'plan_historial', 'plan_sesiones', 'perfil_cuenta', 'privacidad_cuenta',
                                 'plan_borradores'] LOOP
        EXECUTE format('DROP POLICY IF EXISTS propias ON garmin.%I', tabla);
        CONTINUE WHEN NOT (to_regrole('garmin_runtime') IS NOT NULL AND to_regrole('garmin_puente') IS NOT NULL);
        EXECUTE format('CREATE POLICY propias ON garmin.%I FOR ALL TO garmin_runtime '
                       'USING (user_id = garmin.usuario_contexto()) WITH CHECK (user_id = garmin.usuario_contexto())',
                       tabla);
    END LOOP;
END
$$;
DROP POLICY IF EXISTS propio ON garmin.users;
DROP POLICY IF EXISTS propios ON garmin.users_roles;
DROP POLICY IF EXISTS todos ON garmin.roles;
DROP POLICY IF EXISTS propia ON garmin.identidades;
-- Solo si existen los roles: en Amplify amplify_admin no puede crearlos (ver los roles de base)
DO $$
BEGIN
    IF to_regrole('garmin_runtime') IS NOT NULL AND to_regrole('garmin_puente') IS NOT NULL THEN
        CREATE POLICY propio ON garmin.users FOR SELECT TO garmin_runtime USING (id = garmin.usuario_contexto());
        CREATE POLICY propios ON garmin.users_roles FOR SELECT TO garmin_runtime USING (user_id = garmin.usuario_contexto());
        CREATE POLICY todos ON garmin.roles FOR SELECT TO garmin_runtime USING (true);
        CREATE POLICY propia ON garmin.identidades FOR SELECT TO garmin_runtime USING (user_id = garmin.usuario_contexto());
    END IF;
END
$$;
-- Puente de identidad y admisión (spec 0106, T016). Solo lo llama el BFF de Amplify con el rol garmin_puente, que no
-- tiene permiso sobre ninguna tabla: vincula el ID inmutable del proveedor con una cuenta interna exactamente una vez,
-- con el interruptor de altas y el cupo bajo cerrojo. Nunca correo, contraseña ni token; nunca datos deportivos.
CREATE OR REPLACE FUNCTION garmin.id_opaco(sujeto TEXT) RETURNS TEXT
    LANGUAGE sql STABLE SECURITY DEFINER SET search_path = '' AS $$
SELECT encode(sha256(convert_to((SELECT a.sal FROM garmin.admision_cuenta a) || ':' || sujeto, 'UTF8')), 'hex')
$$;

CREATE OR REPLACE FUNCTION garmin.admitir_identidad(sujeto TEXT, verificado BOOLEAN)
    RETURNS TABLE (user_id BIGINT, estado TEXT, propietario BOOLEAN, resultado TEXT)
    LANGUAGE plpgsql SECURITY DEFINER SET search_path = '' AS $$
#variable_conflict use_column
DECLARE
    adm garmin.admision_cuenta%ROWTYPE;
    nuevo BIGINT;
    ordinarias INTEGER;
BEGIN
    IF sujeto IS NULL OR sujeto !~ '^[A-Za-z0-9_-]{1,255}$' THEN
        RAISE EXCEPTION 'identidad no válida' USING ERRCODE = '22023';
    END IF;
    FOR vuelta IN 1..2 LOOP
        RETURN QUERY
            SELECT i.user_id, i.estado,
                   EXISTS (SELECT 1 FROM garmin.users_roles ur JOIN garmin.roles r ON r.id = ur.role_id
                            WHERE ur.user_id = i.user_id AND r.name = 'ROLE_OWNER'), 'existente'::text
              FROM garmin.identidades i WHERE i.auth_subject = sujeto;
        IF FOUND THEN
            RETURN;
        END IF;
        IF vuelta = 1 THEN
            IF NOT coalesce(verificado, false) THEN
                RETURN QUERY SELECT NULL::bigint, NULL::text, false, 'no_verificada'::text;
                RETURN;
            END IF;
            SELECT * INTO adm FROM garmin.admision_cuenta FOR UPDATE;  -- serializa las altas
        END IF;
    END LOOP;
    IF EXISTS (SELECT 1 FROM garmin.supresiones s WHERE s.id_opaco = garmin.id_opaco(sujeto)) THEN
        RETURN QUERY SELECT NULL::bigint, NULL::text, false, 'suprimida'::text;
        RETURN;
    END IF;
    IF adm.unica IS NULL OR NOT adm.interruptor THEN
        RETURN QUERY SELECT NULL::bigint, NULL::text, false, 'cerrada'::text;
        RETURN;
    END IF;
    SELECT count(*) INTO ordinarias FROM garmin.identidades i
     WHERE NOT EXISTS (SELECT 1 FROM garmin.users_roles ur JOIN garmin.roles r ON r.id = ur.role_id
                        WHERE ur.user_id = i.user_id AND r.name = 'ROLE_OWNER');
    IF ordinarias >= (CASE WHEN adm.limites ->> 'cuentas' ~ '^[0-9]{1,6}$' THEN (adm.limites ->> 'cuentas')::int ELSE 0 END) THEN
        RETURN QUERY SELECT NULL::bigint, NULL::text, false, 'cupo'::text;
        RETURN;
    END IF;
    INSERT INTO garmin.users (username) VALUES ('auth:' || sujeto) RETURNING id INTO nuevo;
    INSERT INTO garmin.identidades (user_id, auth_subject) VALUES (nuevo, sujeto);
    INSERT INTO garmin.users_roles (user_id, role_id) SELECT nuevo, r.id FROM garmin.roles r WHERE r.name = 'ROLE_USER';
    INSERT INTO garmin.perfil_cuenta (user_id) VALUES (nuevo);
    RETURN QUERY SELECT nuevo, 'activo'::text, false, 'creada'::text;
END
$$;
REVOKE ALL ON FUNCTION garmin.id_opaco(TEXT), garmin.admitir_identidad(TEXT, BOOLEAN) FROM PUBLIC;
-- Solo si existen los roles: en Amplify amplify_admin no puede crearlos (ver los roles de base)
DO $$
BEGIN
    IF to_regrole('garmin_runtime') IS NOT NULL AND to_regrole('garmin_puente') IS NOT NULL THEN
        GRANT EXECUTE ON FUNCTION garmin.admitir_identidad(TEXT, BOOLEAN) TO garmin_puente;
    END IF;
END
$$;
-- La cuenta propietaria, para el conector MCP personal (spec 0106, T039): exactamente una o ninguna
CREATE OR REPLACE FUNCTION garmin.propietario_mcp() RETURNS BIGINT
    LANGUAGE sql STABLE SECURITY DEFINER SET search_path = '' AS $$
SELECT CASE WHEN count(*) = 1 THEN min(ur.user_id) END
  FROM garmin.users_roles ur JOIN garmin.roles r ON r.id = ur.role_id
  LEFT JOIN garmin.identidades i ON i.user_id = ur.user_id
 WHERE r.name = 'ROLE_OWNER' AND coalesce(i.estado, 'activo') = 'activo'
$$;
REVOKE ALL ON FUNCTION garmin.propietario_mcp() FROM PUBLIC;
-- Solo si existen los roles: en Amplify amplify_admin no puede crearlos (ver los roles de base)
DO $$
BEGIN
    IF to_regrole('garmin_runtime') IS NOT NULL AND to_regrole('garmin_puente') IS NOT NULL THEN
        GRANT EXECUTE ON FUNCTION garmin.propietario_mcp() TO garmin_puente;
    END IF;
END
$$;
-- Si se admiten altas ahora y si queda hueco (spec 0106, T023): el BFF lo mira antes de pedir el alta al proveedor
CREATE OR REPLACE FUNCTION garmin.estado_admision(OUT abierta BOOLEAN, OUT hueco BOOLEAN)
    LANGUAGE sql STABLE SECURITY DEFINER SET search_path = '' AS $$
SELECT coalesce(bool_or(a.interruptor), false),
       coalesce(bool_or((SELECT count(*) FROM garmin.identidades i WHERE NOT EXISTS (
           SELECT 1 FROM garmin.users_roles ur JOIN garmin.roles r ON r.id = ur.role_id
            WHERE ur.user_id = i.user_id AND r.name = 'ROLE_OWNER'))
         < (CASE WHEN a.limites ->> 'cuentas' ~ '^[0-9]{1,6}$' THEN (a.limites ->> 'cuentas')::int ELSE 0 END)), false)
  FROM garmin.admision_cuenta a
$$;
REVOKE ALL ON FUNCTION garmin.estado_admision() FROM PUBLIC;
-- Solo si existen los roles: en Amplify amplify_admin no puede crearlos (ver los roles de base)
DO $$
BEGIN
    IF to_regrole('garmin_runtime') IS NOT NULL AND to_regrole('garmin_puente') IS NOT NULL THEN
        GRANT EXECUTE ON FUNCTION garmin.estado_admision() TO garmin_puente;
    END IF;
END
$$;
-- Cuotas (spec 0106, US4: T042). Todo en la base y atómico: ni contadores en memoria de Next.js ni de Lambda. Los
-- límites salen de garmin.admision_cuenta.limites; si falta uno, vale 0 (cerrado). Las claves son opacas: hash con la
-- sal del despliegue, nunca el correo, la IP ni el id en claro.
CREATE OR REPLACE FUNCTION garmin.clave_opaca(texto TEXT) RETURNS TEXT
    LANGUAGE sql STABLE SECURITY DEFINER SET search_path = '' AS $$
SELECT encode(sha256(convert_to((SELECT a.sal FROM garmin.admision_cuenta a) || ':' || texto, 'UTF8')), 'hex')
$$;

CREATE OR REPLACE FUNCTION garmin.limite(nombre TEXT) RETURNS INTEGER
    LANGUAGE sql STABLE SECURITY DEFINER SET search_path = '' AS $$
SELECT CASE WHEN a.limites ->> nombre ~ '^[0-9]{1,9}$' THEN (a.limites ->> nombre)::int ELSE 0 END
  FROM garmin.admision_cuenta a
$$;

-- Suma `cantidad` al contador si no pasa de `tope`. Todo o nada: si una falla, no se reserva ninguna.
CREATE OR REPLACE FUNCTION garmin.reservar_cuotas(reservas JSONB) RETURNS BOOLEAN
    LANGUAGE plpgsql SECURITY DEFINER SET search_path = '' AS $$
DECLARE
    r RECORD;
BEGIN
    FOR r IN SELECT * FROM jsonb_to_recordset(reservas)
                 AS x(clave TEXT, unidad TEXT, periodo TEXT, tope INTEGER, caduca TIMESTAMPTZ, cantidad INTEGER) LOOP
        IF r.tope IS NULL OR r.cantidad IS NULL OR r.cantidad < 1 OR r.cantidad > r.tope THEN
            RAISE EXCEPTION 'sin cuota' USING ERRCODE = 'P0001';
        END IF;
        INSERT INTO garmin.cuotas_uso AS c (clave_opaca, unidad, periodo_utc, contador, caducidad)
        VALUES (r.clave, r.unidad, r.periodo, r.cantidad, r.caduca)
        ON CONFLICT (clave_opaca, unidad, periodo_utc) DO UPDATE
            SET contador = CASE WHEN c.caducidad < now() THEN EXCLUDED.contador ELSE c.contador + EXCLUDED.contador END,
                caducidad = EXCLUDED.caducidad
            WHERE (CASE WHEN c.caducidad < now() THEN 0 ELSE c.contador END) + EXCLUDED.contador <= r.tope;
        IF NOT FOUND THEN
            RAISE EXCEPTION 'sin cuota' USING ERRCODE = 'P0001';
        END IF;
    END LOOP;
    RETURN true;
EXCEPTION WHEN raise_exception THEN
    RETURN false;  -- deshace lo reservado en este bloque
END
$$;

-- Devuelve una unidad «en curso» (concurrencia). Los contadores mensuales nunca se devuelven: un intento cuenta entero.
CREATE OR REPLACE FUNCTION garmin.liberar_cuota(clave TEXT, unidad TEXT, periodo TEXT) RETURNS VOID
    LANGUAGE sql SECURITY DEFINER SET search_path = '' AS $$
UPDATE garmin.cuotas_uso SET contador = greatest(contador - 1, 0)
 WHERE clave_opaca = clave AND cuotas_uso.unidad = liberar_cuota.unidad AND periodo_utc = periodo
   AND cuotas_uso.unidad LIKE 'en_curso%'
$$;

-- Admisión de una invocación de la Lambda (BFF y MCP, T044). La cuenta propietaria siempre cuenta (para conciliar) y no
-- se bloquea por los topes públicos; una cuenta ordinaria necesita operaciones públicas abiertas, evidencia de coste
-- vigente y hueco en el mes, en su mes, en el minuto y en curso. Devuelve 'ok' o el motivo.
CREATE OR REPLACE FUNCTION garmin.reservar_invocacion(usuario BIGINT, propietario BOOLEAN)
    RETURNS TABLE (resultado TEXT, periodo TEXT)
    LANGUAGE plpgsql SECURITY DEFINER SET search_path = '' AS $$
DECLARE
    a garmin.admision_cuenta%ROWTYPE;
    ahora TIMESTAMPTZ := now();
    mes TEXT := 'M' || to_char(ahora AT TIME ZONE 'UTC', 'YYYY-MM');
    dia TEXT := 'D' || to_char(ahora AT TIME ZONE 'UTC', 'YYYY-MM-DD');
    fin_mes TIMESTAMPTZ := (date_trunc('month', ahora AT TIME ZONE 'UTC') + interval '1 month') AT TIME ZONE 'UTC';
    minuto TEXT := 'en_curso';
    yo TEXT := garmin.clave_opaca('u:' || usuario);
BEGIN
    SELECT * INTO a FROM garmin.admision_cuenta;
    IF propietario THEN
        PERFORM garmin.reservar_cuotas(jsonb_build_array(jsonb_build_object(
            'clave', 'global', 'unidad', 'propietario', 'periodo', mes, 'tope', 2000000000, 'caduca', fin_mes,
            'cantidad', 1)));
        RETURN QUERY SELECT 'ok'::text, dia;
        RETURN;
    END IF;
    IF a.unica IS NULL OR coalesce((a.limites ->> 'operaciones_publicas')::boolean, false) IS NOT TRUE THEN
        RETURN QUERY SELECT 'cerrado'::text, dia;
        RETURN;
    END IF;
    IF NOT (a.limites ->> 'evidencia_hasta' ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}')
       OR (a.limites ->> 'evidencia_hasta')::timestamptz < ahora THEN
        RETURN QUERY SELECT 'sin_evidencia'::text, dia;
        RETURN;
    END IF;
    minuto := 'minuto_' || to_char(ahora AT TIME ZONE 'UTC', 'HH24MI');
    IF NOT garmin.reservar_cuotas(jsonb_build_array(
        jsonb_build_object('clave', 'global', 'unidad', 'publicas', 'periodo', mes,
                           'tope', garmin.limite('invocaciones_mes'), 'caduca', fin_mes, 'cantidad', 1),
        jsonb_build_object('clave', yo, 'unidad', 'publicas', 'periodo', mes,
                           'tope', garmin.limite('invocaciones_usuario_mes'), 'caduca', fin_mes, 'cantidad', 1),
        jsonb_build_object('clave', yo, 'unidad', minuto, 'periodo', dia,
                           'tope', garmin.limite('por_minuto_usuario'), 'caduca', ahora + interval '2 minutes', 'cantidad', 1),
        jsonb_build_object('clave', yo, 'unidad', 'en_curso', 'periodo', dia,
                           'tope', garmin.limite('en_curso_usuario'), 'caduca', ahora + interval '1 minute', 'cantidad', 1),
        jsonb_build_object('clave', 'global', 'unidad', 'en_curso', 'periodo', dia,
                           'tope', garmin.limite('en_curso_global'), 'caduca', ahora + interval '1 minute', 'cantidad', 1))) THEN
        RETURN QUERY SELECT 'cupo'::text, dia;
        RETURN;
    END IF;
    RETURN QUERY SELECT 'ok'::text, dia;
END
$$;

CREATE OR REPLACE FUNCTION garmin.liberar_invocacion(usuario BIGINT, periodo TEXT) RETURNS VOID
    LANGUAGE sql SECURITY DEFINER SET search_path = '' AS $$
SELECT garmin.liberar_cuota(garmin.clave_opaca('u:' || usuario), 'en_curso', periodo);
SELECT garmin.liberar_cuota('global', 'en_curso', periodo);
$$;

-- Intentos de autenticación (T042): correos al día en total y por clave (correo o red, ya resumidos), y entradas
-- por clave en 15 minutos. `clave` es un texto que se resume aquí con la sal; no se guarda.
CREATE OR REPLACE FUNCTION garmin.reservar_intento(accion TEXT, clave TEXT) RETURNS BOOLEAN
    LANGUAGE plpgsql SECURITY DEFINER SET search_path = '' AS $$
DECLARE
    ahora TIMESTAMPTZ := now();
    dia TEXT := 'D' || to_char(ahora AT TIME ZONE 'UTC', 'YYYY-MM-DD');
    franja TEXT := 'f' || (extract(hour FROM ahora AT TIME ZONE 'UTC')::int * 4
                           + extract(minute FROM ahora AT TIME ZONE 'UTC')::int / 15);
    opaca TEXT := garmin.clave_opaca(accion || ':' || coalesce(clave, ''));
BEGIN
    IF accion NOT IN ('registro', 'correo', 'login') THEN
        RETURN false;
    END IF;
    IF accion = 'login' THEN
        RETURN garmin.reservar_cuotas(jsonb_build_array(jsonb_build_object(
            'clave', opaca, 'unidad', 'login_' || franja, 'periodo', dia, 'tope', garmin.limite('intentos_15min'),
            'caduca', ahora + interval '20 minutes', 'cantidad', 1)));
    END IF;
    RETURN garmin.reservar_cuotas(jsonb_build_array(
        jsonb_build_object('clave', 'global', 'unidad', 'correos', 'periodo', dia, 'tope', garmin.limite('correos_dia'),
                           'caduca', ahora + interval '1 day', 'cantidad', 1),
        jsonb_build_object('clave', opaca, 'unidad', 'intentos_' || franja, 'periodo', dia,
                           'tope', garmin.limite('intentos_15min'), 'caduca', ahora + interval '20 minutes', 'cantidad', 1)));
END
$$;

-- Una entrada correcta devuelve su intento: el límite es de fallos seguidos
CREATE OR REPLACE FUNCTION garmin.intento_correcto(clave TEXT) RETURNS VOID
    LANGUAGE plpgsql SECURITY DEFINER SET search_path = '' AS $$
DECLARE
    ahora TIMESTAMPTZ := now();
BEGIN
    UPDATE garmin.cuotas_uso SET contador = 0
     WHERE clave_opaca = garmin.clave_opaca('login:' || coalesce(clave, '')) AND unidad LIKE 'login_f%'
       AND periodo_utc = 'D' || to_char(ahora AT TIME ZONE 'UTC', 'YYYY-MM-DD');
END
$$;

-- Comprobación defensiva de la Lambda (T044): una cuenta ordinaria solo con operaciones públicas abiertas y evidencia
-- de coste vigente. No reserva: eso lo hizo el BFF.
CREATE OR REPLACE FUNCTION garmin.operaciones_publicas_abiertas() RETURNS BOOLEAN
    LANGUAGE sql STABLE SECURITY DEFINER SET search_path = '' AS $$
SELECT coalesce(bool_and(coalesce((a.limites ->> 'operaciones_publicas')::boolean, false)
                AND a.limites ->> 'evidencia_hasta' ~ '^[0-9]{4}-[0-9]{2}-[0-9]{2}'
                AND (a.limites ->> 'evidencia_hasta')::timestamptz >= now()), false)
  FROM garmin.admision_cuenta a
$$;

-- Limpieza de contadores vencidos (la llama el puente de vez en cuando; nunca borra un mes en curso)
CREATE OR REPLACE FUNCTION garmin.limpiar_cuotas() RETURNS INTEGER
    LANGUAGE sql SECURITY DEFINER SET search_path = '' AS $$
WITH borradas AS (DELETE FROM garmin.cuotas_uso WHERE caducidad < now() - interval '1 day' RETURNING 1)
SELECT count(*)::int FROM borradas
$$;

REVOKE ALL ON FUNCTION garmin.clave_opaca(TEXT), garmin.limite(TEXT), garmin.reservar_cuotas(JSONB),
    garmin.liberar_cuota(TEXT, TEXT, TEXT), garmin.reservar_invocacion(BIGINT, BOOLEAN),
    garmin.liberar_invocacion(BIGINT, TEXT), garmin.reservar_intento(TEXT, TEXT), garmin.intento_correcto(TEXT),
    garmin.operaciones_publicas_abiertas(), garmin.limpiar_cuotas() FROM PUBLIC;
-- Solo si existen los roles: en Amplify amplify_admin no puede crearlos (ver los roles de base)
DO $$
BEGIN
    IF to_regrole('garmin_runtime') IS NOT NULL AND to_regrole('garmin_puente') IS NOT NULL THEN
        GRANT EXECUTE ON FUNCTION garmin.reservar_invocacion(BIGINT, BOOLEAN), garmin.liberar_invocacion(BIGINT, TEXT),
            garmin.reservar_intento(TEXT, TEXT), garmin.intento_correcto(TEXT), garmin.limpiar_cuotas() TO garmin_puente;
        GRANT EXECUTE ON FUNCTION garmin.operaciones_publicas_abiertas() TO garmin_runtime;
    END IF;
END
$$;
-- Informe operativo mínimo para el operador (T046): solo recuentos, sin correos, IP, ids ni datos de salud
CREATE OR REPLACE FUNCTION garmin.informe_operativo()
    RETURNS TABLE (indicador TEXT, valor BIGINT)
    LANGUAGE sql STABLE SECURITY DEFINER SET search_path = '' AS $$
SELECT 'cuentas_ordinarias', count(*) FROM garmin.identidades i WHERE NOT EXISTS (
    SELECT 1 FROM garmin.users_roles ur JOIN garmin.roles r ON r.id = ur.role_id
     WHERE ur.user_id = i.user_id AND r.name = 'ROLE_OWNER')
UNION ALL SELECT 'cuentas_suspendidas_o_borrando', count(*) FROM garmin.identidades WHERE estado <> 'activo'
UNION ALL SELECT 'supresiones_pendientes', count(*) FROM garmin.supresiones WHERE estado <> 'completada'
UNION ALL SELECT 'invocaciones_publicas_mes', coalesce(sum(contador), 0) FROM garmin.cuotas_uso
 WHERE clave_opaca = 'global' AND unidad = 'publicas'
   AND periodo_utc = 'M' || to_char(now() AT TIME ZONE 'UTC', 'YYYY-MM')
UNION ALL SELECT 'invocaciones_propietario_mes', coalesce(sum(contador), 0) FROM garmin.cuotas_uso
 WHERE clave_opaca = 'global' AND unidad = 'propietario'
   AND periodo_utc = 'M' || to_char(now() AT TIME ZONE 'UTC', 'YYYY-MM')
UNION ALL SELECT 'correos_hoy', coalesce(sum(contador), 0) FROM garmin.cuotas_uso
 WHERE clave_opaca = 'global' AND unidad = 'correos'
   AND periodo_utc = 'D' || to_char(now() AT TIME ZONE 'UTC', 'YYYY-MM-DD')
UNION ALL SELECT 'bytes_esquema', coalesce(sum(pg_total_relation_size(c.oid)), 0) FROM pg_class c
 WHERE c.relnamespace = 'garmin'::regnamespace AND c.relkind IN ('r', 'm', 't')
$$;
REVOKE ALL ON FUNCTION garmin.informe_operativo() FROM PUBLIC;
-- Eliminación de la cuenta propia en fases (spec 0106, US5: T051). Siempre la cuenta del contexto de la transacción:
-- ninguna función recibe a quién borrar. La cuenta propietaria no se borra por autoservicio.
CREATE OR REPLACE FUNCTION garmin.borrar_cuenta_propia() RETURNS TEXT
    LANGUAGE plpgsql SECURITY DEFINER SET search_path = '' AS $$
DECLARE
    u BIGINT := garmin.usuario_contexto();
    sujeto TEXT;
    tabla TEXT;
BEGIN
    IF u IS NULL THEN
        RAISE EXCEPTION 'sin usuario' USING ERRCODE = '42501';
    END IF;
    IF EXISTS (SELECT 1 FROM garmin.users_roles ur JOIN garmin.roles r ON r.id = ur.role_id
                WHERE ur.user_id = u AND r.name = 'ROLE_OWNER') THEN
        RAISE EXCEPTION 'la cuenta propietaria no se borra así' USING ERRCODE = '42501';
    END IF;
    SELECT auth_subject INTO sujeto FROM garmin.identidades WHERE user_id = u FOR UPDATE;
    IF sujeto IS NULL THEN
        RAISE EXCEPTION 'cuenta sin identidad' USING ERRCODE = '42501';
    END IF;
    -- 1. Marca: desde aquí no entra (admitir la ve «borrando») y el historial del plan no se regenera
    UPDATE garmin.identidades SET estado = 'borrando', actualizado = now() WHERE user_id = u;
    INSERT INTO garmin.supresiones (id_opaco, estado) VALUES (garmin.id_opaco(sujeto), 'pendiente')
        ON CONFLICT (id_opaco) DO NOTHING;
    -- 2. Datos, en orden de dependencias (las sesiones del PDF caen con su importación)
    FOREACH tabla IN ARRAY ARRAY['publicaciones_pdf', 'plan_sesiones', 'importaciones_pdf', 'plan', 'plan_historial',
                                 'plan_borradores', 'notas', 'comidas', 'seguimiento', 'pesos', 'bascula', 'diario',
                                 'metricas', 'cargas', 'actividades', 'perfil_cuenta', 'privacidad_cuenta'] LOOP
        EXECUTE format('DELETE FROM garmin.%I WHERE user_id = $1', tabla) USING u;
    END LOOP;
    DELETE FROM garmin.cuotas_uso WHERE clave_opaca = garmin.clave_opaca('u:' || u);
    UPDATE garmin.supresiones SET estado = 'datos_eliminados', actualizada = now()
     WHERE id_opaco = garmin.id_opaco(sujeto) AND estado = 'pendiente';
    RETURN 'datos_eliminados';
END
$$;

-- Fase final (BFF, tras confirmar el proveedor): quita la cuenta interna y su vínculo. Idempotente.
CREATE OR REPLACE FUNCTION garmin.finalizar_supresion(sujeto TEXT) RETURNS TEXT
    LANGUAGE plpgsql SECURITY DEFINER SET search_path = '' AS $$
DECLARE
    u BIGINT;
BEGIN
    SELECT user_id INTO u FROM garmin.identidades WHERE auth_subject = sujeto AND estado = 'borrando' FOR UPDATE;
    IF u IS NOT NULL THEN
        IF EXISTS (SELECT 1 FROM garmin.plan WHERE user_id = u UNION ALL SELECT 1 FROM garmin.actividades WHERE user_id = u
                   UNION ALL SELECT 1 FROM garmin.notas WHERE user_id = u) THEN
            RETURN 'datos_pendientes';
        END IF;
        DELETE FROM garmin.users WHERE id = u;  -- vínculo, roles, perfil y privacidad caen en cascada
    END IF;
    UPDATE garmin.supresiones SET estado = 'completada', actualizada = now()
     WHERE id_opaco = garmin.id_opaco(sujeto) AND estado IN ('datos_eliminados', 'proveedor_eliminado');
    RETURN CASE WHEN FOUND OR u IS NOT NULL THEN 'completada' ELSE 'sin_cambios' END;
END
$$;

-- Tras restaurar una copia (operador): vuelve a quitar las cuentas que se habían suprimido. Devuelve cuántas.
CREATE OR REPLACE FUNCTION garmin.reaplicar_supresiones() RETURNS INTEGER
    LANGUAGE plpgsql SECURITY DEFINER SET search_path = '' AS $$
DECLARE
    i RECORD;
    n INTEGER := 0;
    tabla TEXT;
BEGIN
    FOR i IN SELECT ide.user_id, ide.auth_subject FROM garmin.identidades ide
              WHERE EXISTS (SELECT 1 FROM garmin.supresiones s WHERE s.id_opaco = garmin.id_opaco(ide.auth_subject)) LOOP
        UPDATE garmin.identidades SET estado = 'borrando' WHERE user_id = i.user_id;
        FOREACH tabla IN ARRAY ARRAY['publicaciones_pdf', 'plan_sesiones', 'importaciones_pdf', 'plan', 'plan_historial',
                                     'plan_borradores', 'notas', 'comidas', 'seguimiento', 'pesos', 'bascula', 'diario',
                                     'metricas', 'cargas', 'actividades'] LOOP
            EXECUTE format('DELETE FROM garmin.%I WHERE user_id = $1', tabla) USING i.user_id;
        END LOOP;
        DELETE FROM garmin.users WHERE id = i.user_id;
        n := n + 1;
    END LOOP;
    RETURN n;
END
$$;
REVOKE ALL ON FUNCTION garmin.borrar_cuenta_propia(), garmin.finalizar_supresion(TEXT), garmin.reaplicar_supresiones()
    FROM PUBLIC;
-- Solo si existen los roles: en Amplify amplify_admin no puede crearlos (ver los roles de base)
DO $$
BEGIN
    IF to_regrole('garmin_runtime') IS NOT NULL AND to_regrole('garmin_puente') IS NOT NULL THEN
        GRANT EXECUTE ON FUNCTION garmin.borrar_cuenta_propia() TO garmin_runtime;
        GRANT EXECUTE ON FUNCTION garmin.finalizar_supresion(TEXT) TO garmin_puente;
    END IF;
END
$$;
-- <<< 0106 común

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
ALTER TABLE garmin.seguimiento ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.plan ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.plan_historial ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.importaciones_pdf ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.sesiones_pdf ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.publicaciones_pdf ENABLE ROW LEVEL SECURITY;
ALTER TABLE garmin.plan_sesiones ENABLE ROW LEVEL SECURITY;

REVOKE ALL ON SCHEMA garmin FROM PUBLIC;
REVOKE ALL ON FUNCTION garmin.guardar_historial_plan() FROM PUBLIC;
REVOKE ALL ON FUNCTION garmin.actualizar_detalle_compacto() FROM PUBLIC;
