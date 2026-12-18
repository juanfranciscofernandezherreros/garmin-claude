// Autenticación del BFF (spec 0106, US1: T022 y T023). Envuelve el proveedor gestionado de Amplify (Better Auth,
// rutas /auth/... de AMPLIFY_BACKEND_URL) sin guardar contraseñas, tokens ni correos: el proveedor verifica el correo,
// manda los enlaces y revoca sesiones; aquí solo se valida la entrada, se deriva la identidad en servidor y se pone o
// se quita la cookie __Host-garmin. Las respuestas son genéricas: no dicen si un correo existe.
//
// Todo lo externo llega por `ctx` para poder probarlo sin red:
//   proveedor(ruta, {method, body, cookie}) → {status, datos, setCookies}
//   admitir(sujeto, verificado)            → resultado de identidades.admitir
//   admision()                             → {abierta, hueco}
//   limitar(accion, clave)                 → true si cabe (cuotas de US4, cuotas.mjs); por defecto, sí
//   correcto(clave)                        → una entrada correcta devuelve su intento
//   origen                                 → el origen propio, ya comprobado
//   cookie                                 → valor de __Host-garmin o undefined
//   ahora()                                → milisegundos (frescura de la sesión)
import { identidadActiva } from './identidades.mjs';

export const COOKIE = '__Host-garmin';
export const DURACION_SESION = 3600;          // segundos de la cookie
export const FRESCURA_MS = 10 * 60 * 1000;    // una sesión reciente para exportar o borrar la cuenta
export const CLAVE_MIN = 6;                   // el mínimo de Amplify durante las pruebas (18/12); antes 12, research D01
export const CLAVE_MAX = 128;
const CORREO = /^[^\s@<>()[\]\\,;:"]{1,64}@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$/;
const AVISO = /^[0-9A-Za-z._-]{1,32}$/;
const TOKEN = /^[A-Za-z0-9._~-]{8,512}$/;
// Vuelta tras los enlaces del proveedor: lista cerrada de rutas propias, nunca una URL que mande el cliente
export const RETORNOS = Object.freeze({ verificado: '/?verificado=1', restablecer: '/?restablecer=1' });

const respuesta = (status, cuerpo = null, extra = {}) => ({ status, cuerpo, ...extra });
const error = (status, code, message, extra = {}) =>
  respuesta(status, { code, message, request_id: null, field_errors: null }, extra);
const GENERICO_ACCESO = () => error(401, 'credenciales', 'Correo o contraseña no válidos.');

export class EntradaNoValida extends Error {}

// JSON estricto: solo los campos admitidos, del tipo esperado y con longitud acotada
export function entradaEstricta(datos, reglas) {
  if (!datos || typeof datos !== 'object' || Array.isArray(datos)) throw new EntradaNoValida('Datos no válidos.');
  for (const clave of Object.keys(datos)) {
    if (!Object.hasOwn(reglas, clave)) throw new EntradaNoValida('Datos no válidos.');
  }
  const limpio = {};
  for (const [clave, [obligatorio, valida]] of Object.entries(reglas)) {
    const valor = datos[clave];
    if (valor === undefined || valor === null) {
      if (obligatorio) throw new EntradaNoValida('Datos no válidos.');
      continue;
    }
    if (!valida(valor)) throw new EntradaNoValida('Datos no válidos.');
    limpio[clave] = valor;
  }
  return limpio;
}

const esCorreo = v => typeof v === 'string' && v.length <= 254 && CORREO.test(v);
const esClave = v => typeof v === 'string' && [...v].length >= CLAVE_MIN && [...v].length <= CLAVE_MAX;
const esClaveActual = v => typeof v === 'string' && v.length >= 1 && [...v].length <= CLAVE_MAX;
const esNombre = v => typeof v === 'string' && v.trim().length >= 1 && [...v].length <= 80;
const esAviso = v => typeof v === 'string' && AVISO.test(v);
const esToken = v => typeof v === 'string' && TOKEN.test(v);

// La cookie propia guarda, codificadas, las cookies de sesión del proveedor (nunca en JavaScript del navegador)
export function cookieDeSesion(setCookies) {
  const sesion = (setCookies ?? []).map(l => String(l).split(';')[0]).filter(c => c.includes('session_token='));
  return sesion.length ? Buffer.from(sesion.join('; ')).toString('base64url') : null;
}
export const ponerCookie = valor =>
  `${COOKIE}=${valor}; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=${DURACION_SESION}`;
export const quitarCookie = () => `${COOKIE}=; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=0`;
export function cookieProveedor(valor) {
  if (typeof valor !== 'string' || !/^[A-Za-z0-9_-]{1,8192}$/.test(valor)) return null;
  return Buffer.from(valor, 'base64url').toString();
}

// La sesión del proveedor, comprobada en servidor; null si no hay, caducó o fue revocada
export async function sesionDelProveedor(ctx, valorCookie = ctx.cookie) {
  const cookie = cookieProveedor(valorCookie);
  if (!cookie) return null;
  const r = await ctx.proveedor('/auth/get-session', { method: 'GET', cookie });
  if (r.status >= 500) throw new Error('proveedor no disponible');
  if (r.status !== 200 || !r.datos?.user?.id) return null;
  return r.datos;
}

// Sesión → identidad interna activa. null si falta, no está verificada o la cuenta no puede entrar.
export async function identidadDeSesion(ctx, valorCookie = ctx.cookie) {
  const sesion = await sesionDelProveedor(ctx, valorCookie);
  if (!sesion || sesion.user.emailVerified !== true) return null;
  const identidad = identidadActiva(await ctx.admitir(sesion.user.id, true));
  return identidad ? { identidad, sesion } : null;
}

export function sesionReciente(sesion, ahora = Date.now()) {
  const creada = Date.parse(sesion?.session?.createdAt ?? '');
  return Number.isFinite(creada) && ahora - creada >= 0 && ahora - creada <= FRESCURA_MS;
}

async function entrar(ctx, { email, password }, mismaCuenta = null) {
  if (!(await (ctx.limitar ?? (async () => true))('login', email))) {
    return error(429, 'demasiadas', 'Demasiados intentos. Prueba más tarde.');
  }
  const r = await ctx.proveedor('/auth/sign-in/email', { method: 'POST', body: { email, password } });
  if (r.status >= 500) return error(503, 'sin_autenticacion', 'Autenticación no disponible.');
  const valor = r.status === 200 ? cookieDeSesion(r.setCookies) : null;
  if (!valor) return GENERICO_ACCESO();
  const sesion = await sesionDelProveedor(ctx, valor);
  const cerrar = async () => { await ctx.proveedor('/auth/sign-out', { method: 'POST', cookie: cookieProveedor(valor) }); };
  if (!sesion) return GENERICO_ACCESO();
  if (mismaCuenta && sesion.user.id !== mismaCuenta) { await cerrar(); return GENERICO_ACCESO(); }
  if (sesion.user.emailVerified !== true) {
    await cerrar();
    return error(403, 'sin_verificar', 'Confirma tu correo con el enlace que te hemos enviado.');
  }
  const admision = await ctx.admitir(sesion.user.id, true);
  const identidad = identidadActiva(admision);
  if (!identidad && admision.estado === 'borrando' && ctx.reanudarBorrado && !mismaCuenta) {
    // Spec 0106 (T051): la eliminación se quedó a medias; con la contraseña recién comprobada se termina
    const fase = await ctx.reanudarBorrado(cookieProveedor(valor), sesion.user.id);
    if (fase === 'completada') return error(410, 'eliminada', 'Tu cuenta se ha eliminado.');
    await cerrar();
    return error(503, 'eliminando', 'Tu cuenta se está eliminando. Vuelve a intentarlo más tarde.');
  }
  if (!identidad) {
    await cerrar();
    if (admision.resultado === 'cerrada' || admision.resultado === 'cupo') {
      return error(503, 'alta_cerrada', 'Ahora mismo no se admiten cuentas nuevas.');
    }
    return error(403, 'prohibido', 'Esta cuenta no puede entrar.');
  }
  await ctx.correcto?.(email);
  return respuesta(mismaCuenta ? 204 : 200, mismaCuenta ? null : { ok: true }, { setCookie: ponerCookie(valor) });
}

const ACEPTADO = () => respuesta(202, { ok: true });

// Las rutas de autenticación del BFF. `datos` ya es JSON decodificado (o null si no se pudo leer).
export async function atenderAuth(ruta, datos, ctx) {
  const limitar = ctx.limitar ?? (async () => true);
  try {
    switch (ruta) {
      case '/api/v1/login':
        return await entrar(ctx, entradaEstricta(datos, { email: [true, esCorreo], password: [true, esClaveActual] }));
      case '/api/v1/auth/registro': {
        const e = entradaEstricta(datos, { email: [true, esCorreo], password: [true, esClave], nombre: [false, esNombre],
                                           aviso: [true, esAviso] });
        const { abierta, hueco } = await ctx.admision();
        if (!abierta) return error(503, 'alta_cerrada', 'Ahora mismo no se admiten cuentas nuevas.');
        if (!hueco) return error(503, 'alta_cerrada', 'Ahora mismo no se admiten cuentas nuevas.');
        if (!(await limitar('registro', e.email))) return error(429, 'demasiadas', 'Demasiados intentos. Prueba más tarde.');
        const r = await ctx.proveedor('/auth/sign-up/email', { method: 'POST', body: {
          email: e.email, password: e.password, ...(e.nombre ? { name: e.nombre.trim() } : {}),
          callbackURL: ctx.origen + RETORNOS.verificado } });
        if (r.status >= 500) return error(503, 'sin_autenticacion', 'Autenticación no disponible.');
        if (r.status === 422 && r.datos?.code === 'PASSWORD_TOO_SHORT') {
          return error(422, 'validacion', 'Datos no válidos.');
        }
        // Alta nueva o correo ya registrado: la misma respuesta (sin enumerar correos). Sin cookie: verificar primero.
        return ACEPTADO();
      }
      case '/api/v1/auth/verificacion/reenviar': {
        const e = entradaEstricta(datos, { email: [true, esCorreo] });
        if (!(await limitar('correo', e.email))) return error(429, 'demasiadas', 'Demasiados intentos. Prueba más tarde.');
        const r = await ctx.proveedor('/auth/send-verification-email', { method: 'POST',
          body: { email: e.email, callbackURL: ctx.origen + RETORNOS.verificado } });
        return r.status >= 500 ? error(503, 'sin_autenticacion', 'Autenticación no disponible.') : ACEPTADO();
      }
      case '/api/v1/auth/recuperar': {
        const e = entradaEstricta(datos, { email: [true, esCorreo] });
        if (!(await limitar('correo', e.email))) return error(429, 'demasiadas', 'Demasiados intentos. Prueba más tarde.');
        const r = await ctx.proveedor('/auth/request-password-reset', { method: 'POST',
          body: { email: e.email, redirectTo: ctx.origen + RETORNOS.restablecer } });
        return r.status >= 500 ? error(503, 'sin_autenticacion', 'Autenticación no disponible.') : ACEPTADO();
      }
      case '/api/v1/auth/restablecer': {
        const e = entradaEstricta(datos, { token: [true, esToken], password: [true, esClave] });
        const r = await ctx.proveedor('/auth/reset-password', { method: 'POST',
          body: { token: e.token, newPassword: e.password } });
        if (r.status >= 500) return error(503, 'sin_autenticacion', 'Autenticación no disponible.');
        if (r.status !== 200) return error(422, 'enlace', 'El enlace no es válido o ha caducado.');
        return respuesta(204, null, { setCookie: quitarCookie() });
      }
      case '/api/v1/auth/salir': {
        entradaEstricta(datos ?? {}, {});
        const cookie = cookieProveedor(ctx.cookie);
        let confirmado = !cookie;
        if (cookie) {
          try {
            confirmado = (await ctx.proveedor('/auth/sign-out', { method: 'POST', cookie })).status === 200;
          } catch {
            confirmado = false;
          }
        }
        // La cookie se quita siempre; si el proveedor no confirmó, la sesión caduca sola (no se dice «revocada»)
        return respuesta(204, null, { setCookie: quitarCookie(), revocada: confirmado });
      }
      case '/api/v1/auth/reautenticar': {
        const e = entradaEstricta(datos, { password: [true, esClaveActual] });
        const actual = await identidadDeSesion(ctx);
        if (!actual) return error(401, 'sin_sesion', 'Inicia sesión.', { setCookie: quitarCookie() });
        return await entrar(ctx, { email: actual.sesion.user.email, password: e.password }, actual.sesion.user.id);
      }
      default:
        return null;
    }
  } catch (e) {
    if (e instanceof EntradaNoValida) return error(422, 'validacion', 'Datos no válidos.');
    return error(503, 'sin_autenticacion', 'Autenticación no disponible.');
  }
}

export const RUTAS_AUTH = Object.freeze(['/api/v1/login', '/api/v1/auth/registro', '/api/v1/auth/verificacion/reenviar',
  '/api/v1/auth/recuperar', '/api/v1/auth/restablecer', '/api/v1/auth/salir', '/api/v1/auth/reautenticar']);
