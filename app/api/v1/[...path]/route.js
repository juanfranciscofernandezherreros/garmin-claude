// API de Amplify (spec 0103, D2). Comprueba la sesión de la cuenta propietaria y pasa la petición a la Lambda privada
// del panel (backend/ de siempre, app/lambda_handler.py). A la Lambda no le llegan ni la cookie ni las cabeceras de
// sesión: solo las de la lista. El usuario sale de su configuración, nunca de la petición.
import { createDatabaseConnector } from '@aws-amplifygen3/db-js';
import { InvokeCommand, LambdaClient } from '@aws-sdk/client-lambda';
import pg from 'pg';
import { gunzipSync } from 'node:zlib';

export const dynamic = 'force-dynamic';
pg.types.setTypeParser(20, (v) => { const n = Number(v); return Number.isSafeInteger(n) ? n : v; });
let pool;
let lambda;
async function sql(query, values) {
  if (!pool) {
    const config = await createDatabaseConnector().pgConfig();
    pool ??= new pg.Pool({ ...config, max: 2, connectionTimeoutMillis: 10000 });
  }
  return (await pool.query(query, values)).rows;
}

function json(data, status = 200) {
  return Response.json(data, { status, headers: { 'Cache-Control': 'private, no-store' } });
}
// Misma forma que ApiError de FastAPI (spec 0103, T003).
const fallo = (status, code, message) => json({code, message, request_id: null, field_errors: null}, status);
const LIMITE_LOGIN = 4096;
const LIMITE_CUERPO = 20000;  // MAXIMO_CUERPO_BYTES del backend
const CABECERAS = ['x-notas', 'if-none-match', 'content-type', 'idempotency-key'];
const DE_VUELTA = ['content-type', 'etag'];
const FUNCION = /^[A-Za-z0-9_-]{1,64}$/;
const REGION = /^arn:aws:amplifygen3:([a-z]{2}(?:-[a-z]+)+-\d):/;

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

async function credenciales(request) {
  const crudo = await leerCuerpo(request, LIMITE_LOGIN);
  if (!crudo) return null;
  try {
    const datos = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(crudo));
    const { email, password } = datos ?? {};
    return typeof email === 'string' && typeof password === 'string' ? { email, password } : null;
  } catch {
    return null;
  }
}

const RUTA_SYNC = '/api/v1/sync';
const RUTA_PUBLICAR = '/api/v1/entrenamientos-pdf/publicaciones';  // D7: crear y programar en Garmin
const RUTA_PDF = '/api/v1/entrenamientos-pdf/interpretar';
const LIMITE_PDF = 4_000_000;  // MAXIMO_PDF_NUBE_BYTES del backend (D6)

// La petición, tal como la espera app/lambda_handler.py, y su respuesta.
async function alPanel(request, origin) {
  const funcion = process.env.GARMIN_LAMBDA_PANEL;
  const region = REGION.exec(process.env.AMPLIFY_BACKEND_BRANCH_ARN ?? '')?.[1];
  if (!funcion || !FUNCION.test(funcion) || !region) return fallo(503, 'sin_base', 'El panel no está configurado.');
  const { pathname, search } = new URL(request.url);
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
  const evento = { method: request.method, path: pathname, query: search.replace(/^\?/, ''), headers,
                   body: cuerpo.length ? cuerpo.toString('base64') : null };
  // Spec 0103, D5: solo sincronizar lleva las credenciales de Garmin (variables secretas de producción). No se
  // registran ni salen en ninguna respuesta; ninguna otra ruta las recibe.
  if (request.method === 'POST' && (pathname === RUTA_SYNC || pathname === RUTA_PUBLICAR
                                   || pathname.startsWith(RUTA_PUBLICAR + '/'))) {
    const email = process.env.GARMIN_EMAIL, clave = process.env.GARMIN_CLAVE;
    if (!email || !clave) return fallo(503, 'sin_credenciales', 'Faltan las credenciales de Garmin en producción.');
    evento.credenciales_garmin = { email, clave };
  }
  // D6: solo leer el PDF lleva la clave de OpenAI (secreto de producción); no se registra ni sale en respuestas.
  if (esPdf) {
    if (!process.env.OPENAI_API_KEY) return fallo(503, 'sin_ia', 'Falta la clave de OpenAI en producción.');
    evento.clave_ia = process.env.OPENAI_API_KEY;
  }
  lambda ??= new LambdaClient({ region });
  const r = await lambda.send(new InvokeCommand({ FunctionName: funcion, Payload: Buffer.from(JSON.stringify(evento)) }));
  if (r.FunctionError || !r.Payload) return fallo(503, 'sin_base', 'No se pudo conectar con el servicio privado.');
  const salida = JSON.parse(Buffer.from(r.Payload).toString('utf-8'));
  let datos = Buffer.from(salida.body ?? '', 'base64');
  if (salida.headers?.['content-encoding'] === 'gzip') datos = gunzipSync(datos);  // la plataforma comprime ella
  const respuesta = new Response([204, 304].includes(salida.statusCode) ? null : datos, { status: salida.statusCode });
  for (const nombre of DE_VUELTA) {
    if (salida.headers?.[nombre]) respuesta.headers.set(nombre, salida.headers[nombre]);
  }
  respuesta.headers.set('Cache-Control', 'private, no-store');
  respuesta.headers.set('X-Content-Type-Options', 'nosniff');
  return respuesta;
}

async function handle(request) {
  const { pathname, origin } = new URL(request.url);
  const deny = () => fallo(403, 'prohibido', 'Inicia sesión con la cuenta propietaria.');
  if (pathname === '/api/v1/health' && request.method === 'GET') return json({status:'ok',api_version:'v1'});
  if (request.headers.get('x-notas') !== '1' ||
      (request.method !== 'GET' && request.headers.get('origin') !== origin)) return deny();
  const cookie = request.cookies.get('__Host-garmin')?.value;
  const login = pathname === '/api/v1/login' && request.method === 'POST';
  if (!login && !cookie) return deny();
  try {
    const base = new URL(process.env.AMPLIFY_BACKEND_URL);
    const headers = {origin:base.origin,apikey:process.env.AMPLIFY_BACKEND_PUBLISHABLE_KEY,'content-type':'application/json'};
    let body;
    if (login) {
      const datos = await credenciales(request);
      if (!datos) return fallo(422, 'validacion', 'Datos no válidos.');
      body = JSON.stringify(datos);
    } else headers.cookie = Buffer.from(cookie,'base64url').toString();
    const auth = await fetch(new URL(login ? '/auth/sign-in/email' : '/auth/get-session', base),{
      headers, method: login?'POST':'GET',body,cache:'no-store',redirect:'error'
    });
    if (!auth.ok) return auth.status >= 500 ? fallo(503, 'sin_autenticacion', 'Autenticación no disponible.') : deny();
    const session = await auth.json();
    if (!session?.user?.id) return deny();
    const [owner] = await sql("SELECT id FROM garmin.users WHERE username=$1 AND id=1", ['auth:'+session.user.id]);
    if (!owner) return deny();
    if (login) {
      const cookies = auth.headers.getSetCookie().map(line=>line.split(';')[0]).filter(c=>c.includes('session_token='));
      if (!cookies.length) return deny();
      const result = json({ok:true});
      result.headers.set('Set-Cookie','__Host-garmin='+Buffer.from(cookies.join('; ')).toString('base64url')+'; Path=/; HttpOnly; Secure; SameSite=Strict; Max-Age=3600');
      return result;
    }
    return await alPanel(request, origin);
  } catch {
    return fallo(503, 'sin_base', 'No se pudo conectar con el servicio privado.');
  }
}
export {handle as GET,handle as POST,handle as PUT,handle as PATCH,handle as DELETE};
