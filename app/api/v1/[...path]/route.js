import { createDatabaseConnector } from '@aws-amplifygen3/db-js';
import pg from 'pg';
import { api } from '../../../../backend-node/api.mts';
import { sincronizador } from '../../../../backend-node/sync.mts';

export const dynamic = 'force-dynamic';
// pg devuelve BIGINT como texto; pg8000 (Python) como entero. Los id del contrato son enteros (spec 0103, T002).
pg.types.setTypeParser(20, (v) => { const n = Number(v); return Number.isSafeInteger(n) ? n : v; });
let pool;
const sync = sincronizador(1);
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

async function handle(request) {
  const { pathname, origin } = new URL(request.url);
  const action = pathname.split('/').pop();
  const deny = () => json({code:'prohibido',message:'Inicia sesión con la cuenta propietaria.'},403);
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
      if (Number(request.headers.get('content-length')) > 4096) return deny();
      const {email,password} = await request.json();
      if (typeof email !== 'string'||typeof password !== 'string') return deny();
      body = JSON.stringify({email,password});
    } else headers.cookie = Buffer.from(cookie,'base64url').toString();
    const auth = await fetch(new URL(login ? '/auth/sign-in/email' : '/auth/get-session', base),{
      headers, method: login?'POST':'GET',body,cache:'no-store',redirect:'error'
    });
    if (!auth.ok) return auth.status >= 500 ? json({message:'Autenticación no disponible.'},503) : deny();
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
    if (action === 'resumen' && request.method==='GET') {
      const items=await sql('SELECT inicio,tipo,distancia_m,duracion_s FROM garmin.actividades WHERE user_id=$1 ORDER BY inicio DESC LIMIT 20',[owner.id]);
      return json({items});
    }
    return api(sql,async()=>Number(owner.id),origin,sync)(request);
  } catch {
    return json({code:'sin_base',message:'No se pudo conectar con el servicio privado.'},503);
  }
}
export {handle as GET,handle as POST,handle as PUT,handle as PATCH,handle as DELETE};
