-- Spec 0106: vuelta atrás de 0106_multiusuario.sql, SOLO antes de cualquier alta y tras una copia verificada. Se aplica
-- entera dentro de una transacción (psql -1 -v ON_ERROR_STOP=1 -f 0106_deshacer.sql). Se para, sin cambiar nada, si hay
-- otra identidad que la del propietario, datos de cuenta, supresiones o dos actividades con el mismo id: después de
-- abrir el registro no se vuelve a la clave global; se cierra el registro y se conserva el esquema ampliado.
-- Los roles garmin_runtime y garmin_puente son del clúster: quedan sin ningún permiso en esta base.

DO $$
BEGIN
    IF to_regclass('garmin.identidades') IS NULL THEN
        RAISE EXCEPTION '0106: la migración no está aplicada';
    END IF;
    IF EXISTS (SELECT 1 FROM garmin.identidades i WHERE NOT EXISTS (
                 SELECT 1 FROM garmin.users_roles ur JOIN garmin.roles r ON r.id = ur.role_id
                  WHERE ur.user_id = i.user_id AND r.name = 'ROLE_OWNER'))
       OR EXISTS (SELECT 1 FROM garmin.perfil_cuenta) OR EXISTS (SELECT 1 FROM garmin.privacidad_cuenta)
       OR EXISTS (SELECT 1 FROM garmin.plan_borradores) OR EXISTS (SELECT 1 FROM garmin.supresiones) THEN
        RAISE EXCEPTION '0106: ya hay altas o datos de cuenta: no se deshace (cerrar el registro y conservar el esquema)';
    END IF;
    IF EXISTS (SELECT id FROM garmin.actividades GROUP BY id HAVING count(*) > 1) THEN
        RAISE EXCEPTION '0106: hay actividades de varias cuentas con el mismo id: no se deshace';
    END IF;
END
$$;

DO $$
DECLARE
    fila RECORD;
BEGIN
    FOR fila IN SELECT tgname, c.relname FROM pg_trigger t JOIN pg_class c ON c.oid = t.tgrelid
                 WHERE c.relnamespace = 'garmin'::regnamespace AND NOT t.tgisinternal
                   AND (t.tgname LIKE '%\_user\_id\_inmutable' OR t.tgname IN ('publicaciones_pdf_mismo_usuario',
                        'plan_sesiones_mismo_usuario', 'users_roles_un_solo_propietario')) LOOP
        EXECUTE format('DROP TRIGGER %I ON garmin.%I', fila.tgname, fila.relname);
    END LOOP;
    FOR fila IN SELECT policyname, tablename FROM pg_policies WHERE schemaname = 'garmin' LOOP
        EXECUTE format('DROP POLICY %I ON garmin.%I', fila.policyname, fila.tablename);
    END LOOP;
    FOR fila IN SELECT p.oid::regprocedure AS firma FROM pg_proc p
                 WHERE p.pronamespace = 'garmin'::regnamespace
                   AND p.proname IN ('usuario_contexto', 'user_id_inmutable', 'sesion_del_mismo_usuario',
                                     'un_solo_propietario', 'admitir_identidad', 'estado_identidad',
                                     'reservar_cuota', 'confirmar_cuota', 'marcar_supresion', 'id_opaco', 'propietario_mcp', 'estado_admision', 'clave_opaca', 'limite', 'reservar_cuotas',
                                     'liberar_cuota', 'reservar_invocacion', 'liberar_invocacion', 'reservar_intento',
                                     'intento_correcto', 'operaciones_publicas_abiertas', 'limpiar_cuotas', 'informe_operativo', 'borrar_cuenta_propia',
                                     'finalizar_supresion', 'reaplicar_supresiones') LOOP
        EXECUTE format('DROP FUNCTION %s', fila.firma);
    END LOOP;
END
$$;

DROP TABLE garmin.identidades, garmin.perfil_cuenta, garmin.privacidad_cuenta, garmin.plan_borradores,
    garmin.supresiones, garmin.admision_cuenta, garmin.cuotas_uso;
DELETE FROM garmin.users_roles WHERE role_id = (SELECT id FROM garmin.roles WHERE name = 'ROLE_OWNER');
DELETE FROM garmin.roles WHERE name = 'ROLE_OWNER';

CREATE OR REPLACE FUNCTION garmin.guardar_historial_plan() RETURNS trigger
LANGUAGE plpgsql SET search_path = '' AS $$
BEGIN
    INSERT INTO garmin.plan_historial (user_id, seccion, clave, datos, actualizado, operacion)
    VALUES (OLD.user_id, OLD.seccion, OLD.clave, OLD.datos, OLD.actualizado, TG_OP);
    RETURN NULL;
END
$$;

REVOKE ALL ON ALL TABLES IN SCHEMA garmin FROM garmin_runtime, garmin_puente;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA garmin FROM garmin_runtime, garmin_puente;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA garmin FROM garmin_runtime, garmin_puente;
REVOKE ALL ON SCHEMA garmin FROM garmin_runtime, garmin_puente;

ALTER TABLE garmin.actividades DROP CONSTRAINT actividades_pkey, ADD PRIMARY KEY (id);
