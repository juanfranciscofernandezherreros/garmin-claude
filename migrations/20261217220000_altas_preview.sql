-- 0106. Abrir las altas SOLO en una base sin propietario, para probar el registro en el preview de la rama
-- (17/12, a petición del propietario). En producción la cuenta propietaria ya tiene ROLE_OWNER (lo da
-- 20261217120000_multiusuario.sql), así que esto no cambia nada. Tope de 3 cuentas; las operaciones del panel para
-- cuentas nuevas siguen cerradas (operaciones_publicas). Antes de integrar en main, sustituir por una migración que
-- vuelva a cerrar (pendiente P10 de la spec).
UPDATE garmin.admision_cuenta
   SET interruptor = true,
       limites = limites || '{"cuentas": 3}'::jsonb,
       version = version + 1,
       actualizado = now()
 WHERE NOT EXISTS (SELECT 1
                     FROM garmin.users_roles ur
                     JOIN garmin.roles r ON r.id = ur.role_id
                    WHERE r.name = 'ROLE_OWNER');
