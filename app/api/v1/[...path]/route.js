// API de Amplify (spec 0103, D2; spec 0106). Comprueba la sesión en el proveedor, deriva en servidor la identidad
// vinculada y activa (app/_lib/identidades.mjs), aplica la lista positiva de operaciones (app/_lib/autorizacion.mjs) y
// pasa la petición a la Lambda privada con el contrato v2. A la Lambda no le llegan ni la cookie ni las cabeceras de
// sesión: solo las de la lista. La identidad nunca sale de la petición del navegador.
import { createHmac, randomBytes } from 'node:crypto';
import { transaccion } from '../../../_lib/base.mjs';
import { autorizar } from '../../../_lib/autorizacion.mjs';
import { atenderAuth, COOKIE, cookieProveedor, identidadDeSesion, quitarCookie, RUTAS_AUTH } from '../../../_lib/auth.mjs';
import { completarEliminacion, sesionSuficiente } from '../../../_lib/cuenta.mjs';
import { intentoCorrecto, MOTIVOS, reservarIntento, reservarInvocacion } from '../../../_lib/cuotas.mjs';
import { admitir, estadoAdmision } from '../../../_lib/identidades.mjs';
import { proveedorAmplify } from '../../../_lib/sesion.mjs';
import { configurado, eventoPanel, invocarPanel } from '../../../_lib/panel.mjs';

export const dynamic = 'force-dynamic';
// Ámbito opaco de la sesión para la web (spec 0106, T031): separa sus cachés por sesión sin decir quién es
const CLAVE_AMBITO = randomBytes(32);
const ambitoDe = sesion => createHmac('sha256', CLAVE_AMBITO)
  .update(String(sesion?.session?.id ?? sesion?.session?.token ?? sesion?.user?.id ?? '')).digest('base64url').slice(0, 22);
function json(data, status = 200) {
  return Response.json(data, { status, headers: { 'Cache-Control': 'private, no-store' } });
}
// Misma forma que ApiError de FastAPI (spec 0103, T003).
const fallo = (status, code, message) => json({code, message, request_id: null, field_errors: null}, status);
const LIMITE_LOGIN = 4096;
const LIMITE_CUERPO = 20000;  // MAXIMO_CUERPO_BYTES del backend
const CABECERAS = ['x-notas', 'if-none-match', 'content-type', 'idempotency-key'];
const DE_VUELTA = ['content-type', 'etag'];

// Lee el cuerpo sin pasar de `limite` bytes, aunque falte Content-Length. null si se pasa.
async function leerCuerpo(request, limite) {
  const lector = request.body?.getReader();
  if (!lector) return Buffer.alloc(0);
  const partes = [];
  let total = 0;
  for (;;) {
    const { value, done } = await lector.read();
    if (done) break;
    total += value.length;
    if (total > limite) { await lector.cancel(); return null; }
    partes.push(value);
  }
  return Buffer.concat(partes);
}

const RUTA_SYNC = '/api/v1/sync';
const RUTA_PUBLICAR = '/api/v1/entrenamientos-pdf/publicaciones';
const RUTA_COMPROBAR_PERSONAL = '/api/v1/garmin-personal/comprobacion';  // spec 0107  // D7: crear y programar en Garmin
const RUTA_PDF = '/api/v1/entrenamientos-pdf/interpretar';
const LIMITE_PDF = 4_000_000;  // MAXIMO_PDF_NUBE_BYTES del backend (D6)

// Una cuenta ordinaria sin el panel abierto (sin función pública u operaciones cerradas) no tiene conexión con Garmin
// todavía: la web lo enseña como aviso, no como error de conexión.
const SIN_GARMIN = [503, 'sin_conexion_garmin', 'Tu cuenta todavía no está conectada a Garmin.'];

// La petición, tal como la espera app/lambda_handler.py, y su respuesta.
async function alPanel(request, origin, identidad) {
  if (!configurado(identidad.rol)) {
    return identidad.rol === 'propietario'
      ? fallo(503, 'cerrado', 'El servicio no está disponible para tu cuenta en este momento.')
      : fallo(...SIN_GARMIN);
  }
  const { pathname, search } = new URL(request.url);
  if (!autorizar(request.method, pathname, identidad.rol, 'web')) return fallo(403, 'prohibido', 'Operación no permitida.');
  const esPdf = request.method === 'POST' && pathname === RUTA_PDF;
  const cuerpo = ['GET', 'DELETE'].includes(request.method) ? Buffer.alloc(0)
    : await leerCuerpo(request, esPdf ? LIMITE_PDF : LIMITE_CUERPO);
  if (!cuerpo) return fallo(400, 'demasiado_grande', 'Petición vacía o demasiado grande.');
  const headers = {};
  for (const nombre of CABECERAS) {
    const valor = request.headers.get(nombre);
    if (valor !== null) headers[nombre] = valor;
  }
  if (request.method !== 'GET') headers.origin = origin;  // ya comprobado: es el propio
  const evento = eventoPanel(identidad, 'web', { method: request.method, path: pathname, query: search.replace(/^\?/, ''),
                                                 headers, body: cuerpo.length ? cuerpo.toString('base64') : null });
  // Spec 0103, D5: solo sincronizar lleva las credenciales de Garmin (variables secretas de producción). No se
  // registran ni salen en ninguna respuesta; ninguna otra ruta las recibe. Spec 0106: solo con la cuenta propietaria
  // (la lista positiva ya lo exige; esto es la segunda barrera).
  const propietaria = identidad.rol === 'propietario';
  if (propietaria && request.method === 'POST' && (pathname === RUTA_SYNC || pathname === RUTA_PUBLICAR
                                   || pathname.startsWith(RUTA_PUBLICAR + '/'))) {
    const email = process.env.GARMIN_EMAIL, clave = process.env.GARMIN_CLAVE;
    if (!email || !clave) return fallo(503, 'sin_credenciales', 'Faltan las credenciales de Garmin en producción.');
    evento.credenciales_garmin = { email, clave };
  }
  // Spec 0107: la clave personal de Garmin (secreto de producción) solo al sincronizar y al comprobarla, y solo con la
  // cuenta propietaria. Sincronizar sin ella sigue como antes; comprobar sin ella, aviso.
  if (propietaria && request.method === 'POST' && (pathname === RUTA_SYNC || pathname === RUTA_COMPROBAR_PERSONAL)) {
    const clavePersonal = process.env.GARMIN_PERSONAL_API_KEY;
    if (clavePersonal) {
      const caduca = /^\d{4}-\d{2}-\d{2}$/.test(process.env.GARMIN_PERSONAL_API_KEY_CADUCA || '')
        ? process.env.GARMIN_PERSONAL_API_KEY_CADUCA : null;
      evento.clave_personal_garmin = { clave: clavePersonal, caduca };
    } else if (pathname === RUTA_COMPROBAR_PERSONAL) {
      return fallo(503, 'sin_clave_personal', 'Falta la clave personal de Garmin en producción.');
    }
  }
  // D6: solo leer el PDF lleva la clave de OpenAI (secreto de producción); no se registra ni sale en respuestas.
  if (propietaria && esPdf) {
    if (!process.env.OPENAI_API_KEY) return fallo(503, 'sin_ia', 'Falta la clave de OpenAI en producción.');
    evento.clave_ia = process.env.OPENAI_API_KEY;
  }
  // Spec 0106 (T044): reserva antes de invocar; sin reserva no hay llamada. El intento cuenta aunque falle.
  const reserva = await reservarInvocacion(transaccion, identidad);
  if (!reserva.ok) {
    const cerrado = ['cerrado', 'sin_evidencia'].includes(reserva.motivo) && identidad.rol !== 'propietario';
    return fallo(...(cerrado ? SIN_GARMIN : MOTIVOS[reserva.motivo]));
  }
  let salida;
  try {
    salida = await invocarPanel(evento);
  } finally {
    await reserva.liberar();
  }
  if (!salida) return fallo(503, 'sin_base', 'No se pudo conectar con el servicio privado.');
  const respuesta = new Response([204, 304].includes(salida.status) ? null : salida.body, { status: salida.status });
  for (const nombre of DE_VUELTA) {
    if (salida.headers[nombre]) respuesta.headers.set(nombre, salida.headers[nombre]);
  }
  respuesta.headers.set('Cache-Control', 'private, no-store');
  respuesta.headers.set('X-Content-Type-Options', 'nosniff');
  return respuesta;
}

// El JSON del cuerpo (null si no se puede leer o se pasa del límite)
async function cuerpoJson(request) {
  const crudo = await leerCuerpo(request, LIMITE_LOGIN);
  if (!crudo) return null;
  try {
    return crudo.length ? JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(crudo)) : {};
  } catch {
    return null;
  }
}

function contexto(request, origin) {
  const ctx = {
    proveedor: proveedorAmplify(), origen: origin, cookie: request.cookies.get(COOKIE)?.value,
    admitir: (sujeto, verificado) => admitir(transaccion, sujeto, verificado),
    admision: () => estadoAdmision(transaccion),
    limitar: (accion, clave) => reservarIntento(transaccion, accion, clave),
    reanudarBorrado: (cookie, sujeto) => completarEliminacion({ proveedor: ctx.proveedor, transaccion }, cookie, sujeto),
    correcto: clave => intentoCorrecto(transaccion, clave),
  };
  return ctx;
}

function aRespuesta(r) {
  const respuesta = r.cuerpo === null ? new Response(null, { status: r.status, headers: { 'Cache-Control': 'private, no-store' } })
    : json(r.cuerpo, r.status);
  if (r.setCookie) respuesta.headers.set('Set-Cookie', r.setCookie);
  return respuesta;
}

async function handle(request) {
  const { pathname, origin } = new URL(request.url);
  if (pathname === '/api/v1/health' && request.method === 'GET') return json({status:'ok',api_version:'v1'});
  // Defensas de origen (no son credenciales): cabecera propia y, en lo que no es GET, el origen exacto
  if (request.headers.get('x-notas') !== '1' ||
      (request.method !== 'GET' && request.headers.get('origin') !== origin)) {
    return fallo(403, 'prohibido', 'Petición no permitida.');
  }
  try {
    const ctx = contexto(request, origin);
    if (RUTAS_AUTH.includes(pathname)) {
      if (request.method !== 'POST') return fallo(405, 'peticion', 'Operación no válida.');
      return aRespuesta(await atenderAuth(pathname, await cuerpoJson(request), ctx));
    }
    // Spec 0106: identidad del ID inmutable del proveedor, verificada y vinculada a una cuenta activa; nunca el correo
    const actual = await identidadDeSesion(ctx);
    if (!actual) {
      const r = fallo(401, 'sin_sesion', 'Inicia sesión.');
      if (ctx.cookie) r.headers.set('Set-Cookie', quitarCookie());
      return r;
    }
    // Spec 0106 (T050, T051): exportar y eliminar, solo con una sesión reciente (reautenticación)
    if (!sesionSuficiente(request.method, pathname, actual.sesion)) {
      return fallo(401, 'reautenticar', 'Vuelve a escribir tu contraseña para continuar.');
    }
    const respuesta = await alPanel(request, origin, actual.identidad);
    if (pathname === '/api/v1/cuenta/eliminacion' && respuesta.status === 200) {
      const fase = await completarEliminacion({ proveedor: ctx.proveedor, transaccion },
                                              cookieProveedor(ctx.cookie), actual.sesion.user.id);
      const r = json(fase === 'completada' ? { estado: 'eliminada', fase } : { estado: 'borrando', fase },
                     fase === 'completada' ? 200 : 202);
      r.headers.set('Set-Cookie', quitarCookie());
      return r;
    }
    if (pathname === '/api/v1/cuenta' && request.method !== 'DELETE' && respuesta.status === 200) {
      const cuenta = await respuesta.json();
      return json({ ...cuenta, ambito_sesion: ambitoDe(actual.sesion) });
    }
    return respuesta;
  } catch {
    return fallo(503, 'sin_base', 'No se pudo conectar con el servicio privado.');
  }
}
export {handle as GET,handle as POST,handle as PUT,handle as PATCH,handle as DELETE};
