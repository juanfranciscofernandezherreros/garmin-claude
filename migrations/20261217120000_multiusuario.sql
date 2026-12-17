-- 0106. Acceso multiusuario en la base de Amplify: el mismo contenido que backend/db/migrations/0106_multiusuario.sql.
-- No se aplica sin autorización expresa del propietario (spec 0106, puerta G).
-- Spec 0106: acceso multiusuario. Migración aditiva sobre una base con el esquema anterior (0103/0102). Se aplica UNA
-- vez, entera dentro de una transacción, tras una copia verificada y con las sincronizaciones paradas:
--   psql -1 -v ON_ERROR_STOP=1 -c "SELECT set_config('garmin.propietario', '<usuario>', true)" -f 0106_multiusuario.sql
-- `garmin.propietario` es el username de la cuenta propietaria (en el PC, el de GARMIN_USUARIO). Sin él solo vale el
-- vínculo histórico de la nube: la fila id=1 con username auth:<subject> y ninguna otra auth:. Si el vínculo falta, es
-- ambiguo o ya hay un propietario, se para y no cambia nada. No elige por correo ni por «el primer usuario».
-- Vuelta atrás, solo antes de cualquier alta: 0106_deshacer.sql.

DO $$
DECLARE
    nombre TEXT := nullif(btrim(coalesce(current_setting('garmin.propietario', true), '')), '');
    propietario BIGINT;
    vinculo TEXT;
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_constraint c JOIN pg_attribute a ON a.attrelid = c.conrelid
                    WHERE c.conname = 'actividades_pkey' AND c.conrelid = 'garmin.actividades'::regclass
                      AND c.conkey = ARRAY[a.attnum] AND a.attname = 'id') THEN
        RAISE EXCEPTION '0106: la migración ya está aplicada (la clave de garmin.actividades ya no es id)';
    END IF;
    IF nombre IS NULL THEN
        IF (SELECT count(*) FROM garmin.users WHERE username LIKE 'auth:%') <> 1 THEN
            RAISE EXCEPTION '0106: sin garmin.propietario hace falta exactamente un vínculo auth: (ausente o ambiguo)';
        END IF;
        SELECT u.id, u.username INTO propietario, vinculo FROM garmin.users u WHERE u.username LIKE 'auth:%';
    ELSE
        SELECT u.id, u.username INTO propietario, vinculo FROM garmin.users u WHERE u.username = nombre;
        IF propietario IS NULL THEN
            RAISE EXCEPTION '0106: garmin.propietario no es ningún usuario de la base';
        END IF;
        IF EXISTS (SELECT 1 FROM garmin.users WHERE username LIKE 'auth:%' AND id <> propietario) THEN
            RAISE EXCEPTION '0106: hay otro vínculo auth: además del propietario (ambiguo)';
        END IF;
    END IF;
    IF vinculo LIKE 'auth:%' AND (propietario <> 1 OR substr(vinculo, 6) !~ '^[A-Za-z0-9_-]{1,255}$') THEN
        RAISE EXCEPTION '0106: el vínculo auth: del propietario no es el histórico (id=1) o no es válido';
    END IF;
    PERFORM set_config('garmin.migracion_propietario', propietario::text, true);
END
$$;

-- Las actividades tienen el id de Garmin: dos cuentas pueden tener el mismo (spec 0106, D04)
ALTER TABLE garmin.actividades DROP CONSTRAINT actividades_pkey, ADD PRIMARY KEY (user_id, id);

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
    limites JSONB NOT NULL DEFAULT '{"cuentas": 10}'::jsonb CHECK (jsonb_typeof(limites) = 'object'),
    sal TEXT NOT NULL DEFAULT md5(random()::text || clock_timestamp()::text),
    actualizado TIMESTAMPTZ NOT NULL DEFAULT now()
);
INSERT INTO garmin.admision_cuenta (unica) VALUES (true) ON CONFLICT (unica) DO NOTHING;

-- Contadores por clave opaca (hash con sal; nunca correo ni IP), unidad y periodo UTC. Reserva antes de consumir.
CREATE TABLE IF NOT EXISTS garmin.cuotas_uso (
    clave_opaca TEXT NOT NULL CHECK (clave_opaca ~ '^(global|[0-9a-f]{64})$'),
    unidad TEXT NOT NULL CHECK (unidad ~ '^[a-z_]{1,32}$'),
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
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'garmin_runtime') THEN
        CREATE ROLE garmin_runtime NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'garmin_puente') THEN
        CREATE ROLE garmin_puente NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS;
    END IF;
    -- Quien aplica el esquema (postgres en local, amplify_admin en la nube) tiene que poder asumirlos con SET ROLE
    EXECUTE format('GRANT garmin_runtime, garmin_puente TO %I', current_user);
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
GRANT USAGE ON SCHEMA garmin TO garmin_runtime, garmin_puente;
GRANT SELECT ON garmin.users, garmin.roles, garmin.users_roles, garmin.identidades TO garmin_runtime;
GRANT SELECT, INSERT, UPDATE, DELETE ON garmin.actividades, garmin.diario, garmin.pesos, garmin.bascula,
    garmin.metricas, garmin.cargas, garmin.notas, garmin.comidas, garmin.seguimiento, garmin.importaciones_pdf,
    garmin.sesiones_pdf, garmin.publicaciones_pdf, garmin.plan, garmin.plan_historial, garmin.plan_sesiones,
    garmin.perfil_cuenta, garmin.privacidad_cuenta, garmin.plan_borradores TO garmin_runtime;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA garmin TO garmin_runtime;
GRANT EXECUTE ON FUNCTION garmin.usuario_contexto(), garmin.compactar_detalle(JSONB) TO garmin_runtime;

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
        EXECUTE format('CREATE POLICY propias ON garmin.%I FOR ALL TO garmin_runtime '
                       'USING (user_id = garmin.usuario_contexto()) WITH CHECK (user_id = garmin.usuario_contexto())',
                       tabla);
    END LOOP;
END
$$;
DROP POLICY IF EXISTS propio ON garmin.users;
CREATE POLICY propio ON garmin.users FOR SELECT TO garmin_runtime USING (id = garmin.usuario_contexto());
DROP POLICY IF EXISTS propios ON garmin.users_roles;
CREATE POLICY propios ON garmin.users_roles FOR SELECT TO garmin_runtime USING (user_id = garmin.usuario_contexto());
DROP POLICY IF EXISTS todos ON garmin.roles;
CREATE POLICY todos ON garmin.roles FOR SELECT TO garmin_runtime USING (true);
DROP POLICY IF EXISTS propia ON garmin.identidades;
CREATE POLICY propia ON garmin.identidades FOR SELECT TO garmin_runtime USING (user_id = garmin.usuario_contexto());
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
GRANT EXECUTE ON FUNCTION garmin.admitir_identidad(TEXT, BOOLEAN) TO garmin_puente;
-- La cuenta propietaria, para el conector MCP personal (spec 0106, T039): exactamente una o ninguna
CREATE OR REPLACE FUNCTION garmin.propietario_mcp() RETURNS BIGINT
    LANGUAGE sql STABLE SECURITY DEFINER SET search_path = '' AS $$
SELECT CASE WHEN count(*) = 1 THEN min(ur.user_id) END
  FROM garmin.users_roles ur JOIN garmin.roles r ON r.id = ur.role_id
  LEFT JOIN garmin.identidades i ON i.user_id = ur.user_id
 WHERE r.name = 'ROLE_OWNER' AND coalesce(i.estado, 'activo') = 'activo'
$$;
REVOKE ALL ON FUNCTION garmin.propietario_mcp() FROM PUBLIC;
GRANT EXECUTE ON FUNCTION garmin.propietario_mcp() TO garmin_puente;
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
GRANT EXECUTE ON FUNCTION garmin.estado_admision() TO garmin_puente;
-- <<< 0106 común

-- Vínculo del propietario: ROLE_OWNER (además de los roles que ya tuviera) y, en la nube, su identidad verificada
INSERT INTO garmin.users_roles (user_id, role_id)
SELECT current_setting('garmin.migracion_propietario')::bigint, id FROM garmin.roles WHERE name = 'ROLE_OWNER';
INSERT INTO garmin.identidades (user_id, auth_subject)
SELECT id, substr(username, 6) FROM garmin.users
 WHERE id = current_setting('garmin.migracion_propietario')::bigint AND username LIKE 'auth:%';
