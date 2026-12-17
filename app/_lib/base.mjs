// Conexión del BFF con la base de Amplify (spec 0103; spec 0106, T016): solo para el puente de identidad, que asume
// el rol garmin_puente en cada transacción. Ninguna consulta de datos deportivos sale de aquí.
import { createDatabaseConnector } from '@aws-amplifygen3/db-js';
import pg from 'pg';

pg.types.setTypeParser(20, (v) => { const n = Number(v); return Number.isSafeInteger(n) ? n : v; });
let pool;
export async function sql(query, values) {
  if (!pool) {
    const config = await createDatabaseConnector().pgConfig();
    pool ??= new pg.Pool({ ...config, max: 2, connectionTimeoutMillis: 10000 });
  }
  return (await pool.query(query, values)).rows;
}
// En Amplify, amplify_admin no puede crear roles ni cambiar de rol: si el rol no existe o no se puede asumir, el
// `SET LOCAL ROLE` se salta y las funciones del puente se llaman como dueño. Se mira una vez por proceso y rol.
const rolesDisponibles = new Map();
const SET_ROLE = /^\s*SET\s+LOCAL\s+ROLE\s+([a-z_][a-z0-9_]*)\s*$/i;
async function rolDisponible(cliente, rol) {
  if (!rolesDisponibles.has(rol)) {
    const { rows } = await cliente.query(
      "SELECT EXISTS (SELECT 1 FROM pg_roles r WHERE r.rolname = $1 AND pg_has_role(current_user, r.oid, 'MEMBER')) AS si",
      [rol]);
    rolesDisponibles.set(rol, rows[0]?.si === true);
  }
  return rolesDisponibles.get(rol);
}
// Varias consultas en una transacción, con la misma conexión; devuelve las filas de la última (spec 0106, T016).
export async function transaccion(consultas) {
  await sql('SELECT 1');  // crea el conjunto si hace falta
  const cliente = await pool.connect();
  try {
    await cliente.query('BEGIN');
    let filas = [];
    for (const [query, values] of consultas) {
      const rol = SET_ROLE.exec(query)?.[1];
      if (rol && !(await rolDisponible(cliente, rol))) continue;
      filas = (await cliente.query(query, values)).rows;
    }
    await cliente.query('COMMIT');
    return filas;
  } catch (e) {
    await cliente.query('ROLLBACK').catch(() => {});
    throw e;
  } finally {
    cliente.release();
  }
}
