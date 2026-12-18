// Puente de identidad del BFF (spec 0106, T016). Con el rol garmin_puente, que no tiene permiso sobre ninguna tabla,
// llama a las dos únicas funciones de la base que necesita: admitir_identidad (vínculo único del ID inmutable del
// proveedor, alta bajo interruptor y cupo) y propietario_mcp. Nunca consulta datos deportivos, ni guarda correo,
// contraseña o token. `transaccion(consultas)` ejecuta [sql, valores][] en una sola transacción y devuelve las filas
// de la última; en producción la da route.js con su conexión, en pruebas un doble.
const SUJETO = /^[A-Za-z0-9_-]{1,255}$/;
const RESULTADOS = new Set(['existente', 'creada', 'no_verificada', 'cerrada', 'cupo', 'suprimida']);
const COMO_PUENTE = ['SET LOCAL ROLE garmin_puente', []];

export async function admitir(transaccion, sujeto, verificado) {
  if (typeof sujeto !== 'string' || !SUJETO.test(sujeto)) return { resultado: 'no_valida' };
  const filas = await transaccion([COMO_PUENTE,
    ['SELECT user_id, estado, propietario, resultado FROM garmin.admitir_identidad($1, $2)', [sujeto, verificado === true]]]);
  const fila = filas?.[0];
  if (!fila || !RESULTADOS.has(fila.resultado)) throw new Error('respuesta de identidad no reconocida');
  const userId = fila.user_id === null ? null : Number(fila.user_id);
  if (userId !== null && !(Number.isSafeInteger(userId) && userId > 0)) throw new Error('identidad no válida');
  return { userId, estado: fila.estado, rol: fila.propietario ? 'propietario' : 'usuario', resultado: fila.resultado };
}

// La identidad de la petición, solo si la cuenta está vinculada y activa; null si no (se deniega sin más detalle).
export function identidadActiva(admision) {
  if (!['existente', 'creada'].includes(admision?.resultado) || admision.estado !== 'activo') return null;
  return { user_id: admision.userId, rol: admision.rol };
}

export async function propietarioMcp(transaccion) {
  const filas = await transaccion([COMO_PUENTE, ['SELECT garmin.propietario_mcp() AS user_id', []]]);
  const id = Number(filas?.[0]?.user_id);
  return Number.isSafeInteger(id) && id > 0 ? { user_id: id, rol: 'propietario' } : null;
}

// Si se admiten altas y si queda hueco, sin datos de ninguna cuenta
export async function estadoAdmision(transaccion) {
  const filas = await transaccion([COMO_PUENTE, ['SELECT abierta, hueco FROM garmin.estado_admision()', []]]);
  return { abierta: filas?.[0]?.abierta === true, hueco: filas?.[0]?.hueco === true };
}
