-- 0106. Registro abierto por defecto (18/12, decisión del propietario: «por defecto se permita el registro»).
-- Sustituye a 20261217220000_altas_preview.sql, que solo abría en una base sin propietario: ahora se abre en todos
-- los entornos de Amplify, también en producción al integrar. Se conserva el tope de cuentas de cada base
-- (limites.cuentas) y las operaciones del panel para cuentas nuevas siguen cerradas (operaciones_publicas) hasta que
-- el propietario las abra. Para cerrar: UPDATE garmin.admision_cuenta SET interruptor = false.
ALTER TABLE garmin.admision_cuenta ALTER COLUMN interruptor SET DEFAULT true;
UPDATE garmin.admision_cuenta
   SET interruptor = true,
       version = version + 1,
       actualizado = now()
 WHERE NOT interruptor;
