-- 0106. Aislamiento por usuario en la base de Amplify sin roles propios. La migración 20261217120000 no puede crear
-- garmin_runtime ni garmin_puente en Amplify (amplify_admin no tiene CREATEROLE ni puede hacer SET ROLE), así que sus
-- políticas por usuario no se aplican. Esta fuerza RLS al dueño en las tablas de datos. En una base con esos roles
-- (PostgreSQL local) no cambia nada.
-- Sin roles de base (Amplify: amplify_admin, dueño de las tablas, no puede crear roles ni cambiar de rol). La segunda
-- barrera por usuario se mantiene forzando RLS al propio dueño en las tablas de datos: con garmin.usuario fijado en la
-- transacción (lo hacen siempre las conexiones del panel) solo ve y escribe sus filas; sin él (migraciones,
-- funciones del puente, operaciones del propietario con `aws amplifygen3 db`) ve todas; con un valor no válido, ninguna.
-- No protege si el rol tiene BYPASSRLS o es superusuario: garmin.aislamiento_base() lo dice.
DO $$
DECLARE
    tabla TEXT;
BEGIN
    FOREACH tabla IN ARRAY ARRAY['actividades', 'diario', 'pesos', 'bascula', 'metricas', 'cargas', 'notas', 'comidas',
                                 'seguimiento', 'importaciones_pdf', 'sesiones_pdf', 'publicaciones_pdf', 'plan',
                                 'plan_historial', 'plan_sesiones', 'perfil_cuenta', 'privacidad_cuenta',
                                 'plan_borradores'] LOOP
        EXECUTE format('DROP POLICY IF EXISTS propias_dueno ON garmin.%I', tabla);
        IF to_regrole('garmin_runtime') IS NULL OR to_regrole('garmin_puente') IS NULL THEN
            EXECUTE format('CREATE POLICY propias_dueno ON garmin.%I FOR ALL TO %I '
                           'USING (CASE WHEN coalesce(current_setting(''garmin.usuario'', true), '''') = '''' THEN true '
                           'ELSE user_id = garmin.usuario_contexto() END) '
                           'WITH CHECK (CASE WHEN coalesce(current_setting(''garmin.usuario'', true), '''') = '''' THEN true '
                           'ELSE user_id = garmin.usuario_contexto() END)', tabla, current_user);
            EXECUTE format('ALTER TABLE garmin.%I FORCE ROW LEVEL SECURITY', tabla);
        ELSE
            EXECUTE format('ALTER TABLE garmin.%I NO FORCE ROW LEVEL SECURITY', tabla);
        END IF;
    END LOOP;
END
$$;
-- Si la RLS forzada protege de verdad al rol que conecta (sin BYPASSRLS ni superusuario)
CREATE OR REPLACE FUNCTION garmin.aislamiento_base() RETURNS BOOLEAN
    LANGUAGE sql STABLE SET search_path = '' AS $$
SELECT NOT (r.rolsuper OR r.rolbypassrls) FROM pg_catalog.pg_roles r WHERE r.rolname = current_user
$$;
