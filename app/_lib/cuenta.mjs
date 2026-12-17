// Ciclo de vida de la cuenta en el BFF (spec 0106, US5: T050 y T051).
// - Exportar y eliminar exigen una sesión reciente (reautenticación en los últimos 10 minutos): no basta la cookie.
// - Eliminar va en fases: la Lambda borra los datos y marca la cuenta «borrando» (ya no entra); aquí se pide al
//   proveedor que borre su usuario y, si lo confirma, se quita la cuenta interna y el vínculo (finalizar_supresion).
//   Si el proveedor falla, la cuenta queda «borrando» sin acceso; al volver a entrar con su contraseña se reanuda.
//   Nunca se reabre ni se borra otra cuenta: la base decide a quién por el contexto o por el sujeto verificado.
import { sesionReciente } from './auth.mjs';

const COMO_PUENTE = ['SET LOCAL ROLE garmin_puente', []];
export const RUTAS_RECIENTES = Object.freeze([['POST', '/api/v1/cuenta/exportacion'], ['GET', '/api/v1/cuenta/exportacion'],
                                              ['POST', '/api/v1/cuenta/eliminacion']]);

export function exigeSesionReciente(metodo, ruta) {
  return RUTAS_RECIENTES.some(([m, r]) => m === metodo && r === ruta);
}

export function sesionSuficiente(metodo, ruta, sesion, ahora = Date.now()) {
  return !exigeSesionReciente(metodo, ruta) || sesionReciente(sesion, ahora);
}

// Fases del proveedor y final. `cookie` es la del proveedor (sin codificar). Devuelve 'completada' o 'proveedor_pendiente'.
export async function completarEliminacion({ proveedor, transaccion }, cookie, sujeto) {
  let borrado = false;
  try {
    const r = await proveedor('/auth/delete-user', { method: 'POST', cookie, body: {} });
    borrado = r.status === 200;
  } catch {
    borrado = false;
  }
  if (!borrado) return 'proveedor_pendiente';
  try {
    const [fila] = await transaccion([COMO_PUENTE, ['SELECT garmin.finalizar_supresion($1) AS fase', [sujeto]]]);
    return fila?.fase === 'datos_pendientes' ? 'proveedor_pendiente' : 'completada';
  } catch {
    return 'proveedor_pendiente';  // el operador lo termina con garmin.finalizar_supresion (infra/README.md)
  }
}
