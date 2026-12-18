// Lista positiva de operaciones del BFF (spec 0106, T018). La misma que OPERACIONES de backend/app/api/security.py
// (una prueba del backend lo comprueba) y que specs/0106-amplify-multiusuario/contracts/matriz-operaciones.md.
// «usuario»: cualquier cuenta activa verificada; «propietario»: la cuenta con ROLE_OWNER; «mcp»: el conector personal
// del propietario, solo lectura. Lo que no está se deniega antes de invocar la Lambda. Las capacidades que enseña la
// interfaz no son un permiso: este control y el de la Lambda lo son.
const SEG = '[A-Za-z0-9_-]{1,64}';
const FECHA = '[0-9]{4}-[0-9]{2}-[0-9]{2}';
const CLAVE_PLAN = "(?:[A-Za-z0-9_.~!$&'()*+,;=:@-]|%[0-9A-Fa-f]{2}){1,200}(?:/(?:[A-Za-z0-9_.~!$&'()*+,;=:@-]|%[0-9A-Fa-f]{2}){1,200}){0,4}";
const TODOS = ['usuario', 'propietario'];
const PROPIETARIO = ['propietario'];
const LECTURA = ['usuario', 'propietario', 'mcp'];

export const OPERACIONES = Object.freeze([
  ['GET', '/api/v1/health', TODOS],
  ['GET', '/api/v1/bascula', LECTURA],
  ['PUT', `/api/v1/bascula/${FECHA}`, TODOS],
  ['DELETE', `/api/v1/bascula/${FECHA}`, TODOS],
  ['GET', '/api/v1/comidas', LECTURA],
  ['POST', '/api/v1/comidas', TODOS],
  ['PATCH', '/api/v1/comidas/[0-9]{1,18}', TODOS],
  ['DELETE', '/api/v1/comidas/[0-9]{1,18}', TODOS],
  ['GET', '/api/v1/comparacion', LECTURA],
  ['GET', '/api/v1/dashboard', TODOS],
  ['POST', '/api/v1/entrenamientos-pdf/interpretar', PROPIETARIO],
  ['GET', '/api/v1/entrenamientos-pdf/publicaciones', PROPIETARIO],
  ['POST', '/api/v1/entrenamientos-pdf/publicaciones', PROPIETARIO],
  ['POST', `/api/v1/entrenamientos-pdf/publicaciones/${SEG}/programar`, PROPIETARIO],
  ['GET', '/api/v1/estado', LECTURA],
  ['GET', '/api/v1/notas', LECTURA],
  ['POST', '/api/v1/notas', TODOS],
  ['PATCH', '/api/v1/notas/[0-9]{1,18}', TODOS],
  ['DELETE', '/api/v1/notas/[0-9]{1,18}', TODOS],
  ['GET', '/api/v1/peso', LECTURA],
  ['PUT', `/api/v1/peso/${FECHA}`, TODOS],
  ['DELETE', `/api/v1/peso/${FECHA}`, TODOS],
  ['GET', '/api/v1/plan', LECTURA],
  ['PATCH', '/api/v1/plan', TODOS],
  ['GET', '/api/v1/plan/borrador', TODOS],
  ['PUT', `/api/v1/plan/borrador/${SEG}/${CLAVE_PLAN}`, TODOS],
  ['DELETE', `/api/v1/plan/borrador/${SEG}/${CLAVE_PLAN}`, TODOS],
  ['DELETE', '/api/v1/plan/borrador', TODOS],
  ['POST', '/api/v1/plan/borrador/publicar', TODOS],
  ['PUT', `/api/v1/plan/${SEG}/${CLAVE_PLAN}`, TODOS],
  ['DELETE', `/api/v1/plan/${SEG}/${CLAVE_PLAN}`, TODOS],
  ['GET', '/api/v1/recalculo', LECTURA],
  ['POST', '/api/v1/recalculo', PROPIETARIO],
  ['GET', '/api/v1/seguimiento', LECTURA],
  ['PUT', `/api/v1/seguimiento/${FECHA}`, TODOS],
  ['DELETE', `/api/v1/seguimiento/${FECHA}`, TODOS],
  ['POST', '/api/v1/sync', PROPIETARIO],
  ['POST', '/api/v1/garmin-personal/comprobacion', PROPIETARIO],  // spec 0107
  ['GET', '/api/v1/vistas', LECTURA],
  ['GET', '/api/v1/cuenta', TODOS],
  ['PATCH', '/api/v1/cuenta', TODOS],
  ['PUT', '/api/v1/cuenta/privacidad', TODOS],
  ['POST', '/api/v1/cuenta/exportacion', TODOS],
  ['GET', '/api/v1/cuenta/exportacion', TODOS],
  ['POST', '/api/v1/cuenta/eliminacion', TODOS],
  ['GET', '/api/v1/vistas/actividad/[0-9]{1,20}', LECTURA],
].map(([m, p, q]) => Object.freeze([m, p, Object.freeze([...q])])));

const COMPILADAS = OPERACIONES.map(([m, p, q]) => [m, new RegExp(`^(?:${p})$`), q]);
const PROHIBIDO = /\/\/|\/\.{1,2}(?:\/|$)|\\|%(?:2[eEfF]|5[cC]|00)|[\x00-\x20\x7f]/;

export function rutaCanonica(ruta) {
  return typeof ruta === 'string' && ruta.startsWith('/api/v1/') && !PROHIBIDO.test(ruta);
}

export function autorizar(metodo, ruta, rol, origen = 'web') {
  if (!['usuario', 'propietario'].includes(rol) || !['web', 'mcp'].includes(origen) || !rutaCanonica(ruta)) return false;
  if (origen === 'mcp' && (rol !== 'propietario' || metodo !== 'GET')) return false;
  const quien = origen === 'mcp' ? 'mcp' : rol;
  return COMPILADAS.some(([m, patron, q]) => m === metodo && patron.test(ruta) && q.includes(quien));
}
