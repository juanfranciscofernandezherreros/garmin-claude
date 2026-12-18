// Spec 0106, T020: contrato del BFF de autenticación con un proveedor y una base de mentira. Sin red ni correos.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { atenderAuth, COOKIE, cookieDeSesion, FRESCURA_MS, identidadDeSesion, sesionReciente } from './auth.mjs';

// Proveedor sintético: cuentas en memoria, sesiones con token propio, verificación y revocación
function proveedorFalso({ caido = false } = {}) {
  const cuentas = new Map();      // correo → {id, clave, verificado}
  const sesiones = new Map();     // token → {id, creada}
  const llamadas = [];
  let n = 0;
  const conToken = id => { const token = `tok${++n}`; sesiones.set(token, { id, creada: new Date().toISOString() });
    return [`better-auth.session_token=${token}; Path=/; HttpOnly`, 'otra=1'] };
  const token = cookie => /session_token=([^;]+)/.exec(cookie ?? '')?.[1];
  async function proveedor(ruta, { method, body, cookie } = {}) {
    llamadas.push({ ruta, method, body, cookie });
    if (caido) return { status: 503, datos: null, setCookies: [] };
    switch (ruta) {
      case '/auth/sign-up/email':
        if (cuentas.has(body.email)) return { status: 422, datos: { code: 'USER_ALREADY_EXISTS' }, setCookies: [] };
        cuentas.set(body.email, { id: `sujeto_${cuentas.size + 1}`, clave: body.password, verificado: false });
        return { status: 200, datos: {}, setCookies: [] };
      case '/auth/sign-in/email': {
        const c = cuentas.get(body.email);
        if (!c || c.clave !== body.password) return { status: 401, datos: { code: 'INVALID' }, setCookies: [] };
        return { status: 200, datos: {}, setCookies: conToken(c.id) };
      }
      case '/auth/get-session': {
        const s = sesiones.get(token(cookie));
        if (!s) return { status: 200, datos: null, setCookies: [] };
        const [correo, c] = [...cuentas].find(([, v]) => v.id === s.id);
        return { status: 200, datos: { user: { id: c.id, email: correo, emailVerified: c.verificado },
                                       session: { createdAt: s.creada } }, setCookies: [] };
      }
      case '/auth/sign-out':
        sesiones.delete(token(cookie));
        return { status: 200, datos: {}, setCookies: [] };
      case '/auth/send-verification-email':
      case '/auth/request-password-reset':
        return { status: 200, datos: {}, setCookies: [] };
      case '/auth/reset-password':
        return body.token === 'token-valido-123'
          ? (sesiones.clear(), { status: 200, datos: {}, setCookies: [] }) : { status: 400, datos: {}, setCookies: [] };
      default:
        throw new Error('ruta inesperada ' + ruta);
    }
  }
  return { proveedor, cuentas, sesiones, llamadas };
}

function contexto(p, { abierta = true, hueco = true, cupo = 10, cookie, limitar } = {}) {
  const vinculos = new Map();
  let siguiente = 2;
  return {
    proveedor: p.proveedor, origen: 'https://panel.ejemplo.invalid', cookie, limitar,
    admision: async () => ({ abierta, hueco }),
    admitir: async (sujeto, verificado) => {
      if (vinculos.has(sujeto)) return { userId: vinculos.get(sujeto), estado: 'activo', rol: 'usuario', resultado: 'existente' };
      if (!verificado) return { userId: null, estado: null, rol: 'usuario', resultado: 'no_verificada' };
      if (!abierta) return { userId: null, estado: null, rol: 'usuario', resultado: 'cerrada' };
      if (vinculos.size >= cupo) return { userId: null, estado: null, rol: 'usuario', resultado: 'cupo' };
      vinculos.set(sujeto, siguiente++);
      return { userId: vinculos.get(sujeto), estado: 'activo', rol: 'usuario', resultado: 'creada' };
    },
    vinculos,
  };
}
const valorCookie = r => /__Host-garmin=([^;]*)/.exec(r.setCookie ?? '')?.[1];
const CLAVE = 'una clave larga de prueba';

test('registro: respuesta genérica, sin cookie, verificación obligatoria y sin enumerar correos', async () => {
  const p = proveedorFalso();
  const ctx = contexto(p);
  const a = await atenderAuth('/api/v1/auth/registro', { email: 'a@ejemplo.invalid', password: CLAVE, aviso: 'v1' }, ctx);
  const b = await atenderAuth('/api/v1/auth/registro', { email: 'a@ejemplo.invalid', password: CLAVE, aviso: 'v1' }, ctx);
  assert.deepEqual([a.status, b.status], [202, 202]);
  assert.deepEqual(a.cuerpo, b.cuerpo);
  assert.equal(a.setCookie, undefined);
  assert.equal(p.cuentas.size, 1);
  assert.equal(p.llamadas[0].body.callbackURL, 'https://panel.ejemplo.invalid/?verificado=1');
  // Sin verificar no entra y su sesión del proveedor se cierra
  const sinVerificar = await atenderAuth('/api/v1/login', { email: 'a@ejemplo.invalid', password: CLAVE }, ctx);
  assert.equal(sinVerificar.status, 403);
  assert.equal(sinVerificar.setCookie, undefined);
  assert.equal(p.sesiones.size, 0);
  assert.equal(ctx.vinculos.size, 0);
});

test('registro: entrada estricta, cerrado, sin hueco, límite y proveedor caído', async () => {
  const p = proveedorFalso();
  for (const malo of [null, [], {}, { email: 'a@ejemplo.invalid', password: 'corta', aviso: 'v1' },
                      { email: 'no-es-correo', password: CLAVE, aviso: 'v1' },
                      { email: 'a@ejemplo.invalid', password: CLAVE },
                      { email: 'a@ejemplo.invalid', password: CLAVE, aviso: 'v1', rol: 'propietario' },
                      { email: 'a@ejemplo.invalid', password: CLAVE, aviso: 'v1', user_id: 1 },
                      { email: 'a@ejemplo.invalid', password: 'x'.repeat(129), aviso: 'v1' }]) {
    assert.equal((await atenderAuth('/api/v1/auth/registro', malo, contexto(p))).status, 422, JSON.stringify(malo));
  }
  const ok = { email: 'a@ejemplo.invalid', password: CLAVE, aviso: 'v1' };
  assert.equal((await atenderAuth('/api/v1/auth/registro', ok, contexto(p, { abierta: false }))).status, 503);
  assert.equal((await atenderAuth('/api/v1/auth/registro', ok, contexto(p, { hueco: false }))).status, 503);
  assert.equal((await atenderAuth('/api/v1/auth/registro', ok, contexto(p, { limitar: async () => false }))).status, 429);
  assert.equal(p.llamadas.length, 0, 'nada llega al proveedor si no procede');
  assert.equal((await atenderAuth('/api/v1/auth/registro', ok, contexto(proveedorFalso({ caido: true })))).status, 503);
});

test('login, sesión verificada en servidor, salir y sesión revocada', async () => {
  const p = proveedorFalso();
  const ctx = contexto(p);
  await atenderAuth('/api/v1/auth/registro', { email: 'b@ejemplo.invalid', password: CLAVE, aviso: 'v1' }, ctx);
  p.cuentas.get('b@ejemplo.invalid').verificado = true;
  assert.equal((await atenderAuth('/api/v1/login', { email: 'b@ejemplo.invalid', password: 'otra clave mala' }, ctx)).status, 401);
  assert.equal((await atenderAuth('/api/v1/login', { email: 'nadie@ejemplo.invalid', password: CLAVE }, ctx)).status, 401);
  const r = await atenderAuth('/api/v1/login', { email: 'b@ejemplo.invalid', password: CLAVE }, ctx);
  assert.equal(r.status, 200);
  assert.match(r.setCookie, /^__Host-garmin=[A-Za-z0-9_-]+; Path=\/; HttpOnly; Secure; SameSite=Strict; Max-Age=3600$/);
  const valor = valorCookie(r);
  assert.ok(!Buffer.from(valor, 'base64url').toString().includes('otra=1'), 'solo la cookie de sesión');
  const actual = await identidadDeSesion({ ...ctx, cookie: valor });
  assert.deepEqual(actual.identidad, { user_id: 2, rol: 'usuario' });
  // Una segunda entrada no crea otra cuenta
  await atenderAuth('/api/v1/login', { email: 'b@ejemplo.invalid', password: CLAVE }, ctx);
  assert.equal(ctx.vinculos.size, 1);
  // Salir: revoca en el proveedor y quita la cookie; la cookie vieja ya no vale
  const salir = await atenderAuth('/api/v1/auth/salir', null, { ...ctx, cookie: valor });
  assert.equal(salir.status, 204);
  assert.match(salir.setCookie, /Max-Age=0/);
  assert.equal(salir.revocada, true);
  assert.equal(await identidadDeSesion({ ...ctx, cookie: valor }), null);
  // Cookies falsas o manipuladas
  for (const falsa of [undefined, '', 'no base64!', Buffer.from('better-auth.session_token=inventado').toString('base64url')]) {
    assert.equal(await identidadDeSesion({ ...ctx, cookie: falsa }), null);
  }
});

test('alta cerrada o cupo agotado: una cuenta verificada nueva no entra; una ya admitida sí', async () => {
  const p = proveedorFalso();
  const abierto = contexto(p, { cupo: 1 });
  for (const correo of ['c@ejemplo.invalid', 'd@ejemplo.invalid']) {
    await atenderAuth('/api/v1/auth/registro', { email: correo, password: CLAVE, aviso: 'v1' }, abierto);
    p.cuentas.get(correo).verificado = true;
  }
  assert.equal((await atenderAuth('/api/v1/login', { email: 'c@ejemplo.invalid', password: CLAVE }, abierto)).status, 200);
  const sinHueco = await atenderAuth('/api/v1/login', { email: 'd@ejemplo.invalid', password: CLAVE }, abierto);
  assert.equal(sinHueco.status, 503);
  assert.equal(sinHueco.setCookie, undefined);
});

test('reenviar, recuperar y restablecer: genéricos, retorno cerrado y token caducado', async () => {
  const p = proveedorFalso();
  const ctx = contexto(p);
  for (const ruta of ['/api/v1/auth/verificacion/reenviar', '/api/v1/auth/recuperar']) {
    assert.equal((await atenderAuth(ruta, { email: 'nadie@ejemplo.invalid' }, ctx)).status, 202);
    assert.equal((await atenderAuth(ruta, { email: 'x@ejemplo.invalid', redirectTo: 'https://malo' }, ctx)).status, 422);
    assert.equal((await atenderAuth(ruta, { email: 'x@ejemplo.invalid' }, { ...ctx, limitar: async () => false })).status, 429);
  }
  assert.equal(p.llamadas.find(l => l.ruta === '/auth/request-password-reset').body.redirectTo,
               'https://panel.ejemplo.invalid/?restablecer=1');
  assert.equal((await atenderAuth('/api/v1/auth/restablecer', { token: 'token-caducado-1', password: CLAVE }, ctx)).status, 422);
  const ok = await atenderAuth('/api/v1/auth/restablecer', { token: 'token-valido-123', password: CLAVE }, ctx);
  assert.equal(ok.status, 204);
  assert.match(ok.setCookie, /Max-Age=0/);
  assert.equal((await atenderAuth('/api/v1/auth/restablecer', { token: 'token-valido-123', password: 'corta' }, ctx)).status, 422);
});

test('reautenticar: solo la misma cuenta, con sesión, y deja una sesión reciente', async () => {
  const p = proveedorFalso();
  const ctx = contexto(p);
  await atenderAuth('/api/v1/auth/registro', { email: 'e@ejemplo.invalid', password: CLAVE, aviso: 'v1' }, ctx);
  p.cuentas.get('e@ejemplo.invalid').verificado = true;
  const valor = valorCookie(await atenderAuth('/api/v1/login', { email: 'e@ejemplo.invalid', password: CLAVE }, ctx));
  assert.equal((await atenderAuth('/api/v1/auth/reautenticar', { password: CLAVE }, ctx)).status, 401);
  assert.equal((await atenderAuth('/api/v1/auth/reautenticar', { password: 'mala clave larga' }, { ...ctx, cookie: valor })).status, 401);
  const r = await atenderAuth('/api/v1/auth/reautenticar', { password: CLAVE, fresh: true }, { ...ctx, cookie: valor });
  assert.equal(r.status, 422, 'no se acepta un «fresh» del cliente');
  const bien = await atenderAuth('/api/v1/auth/reautenticar', { password: CLAVE }, { ...ctx, cookie: valor });
  assert.equal(bien.status, 204);
  const nueva = await identidadDeSesion({ ...ctx, cookie: valorCookie(bien) });
  assert.ok(sesionReciente(nueva.sesion));
  assert.ok(!sesionReciente({ session: { createdAt: new Date(Date.now() - FRESCURA_MS - 1000).toISOString() } }));
  assert.ok(!sesionReciente({ session: { createdAt: 'no es fecha' } }));
});

test('proveedor caído: 503 sin cookie; ruta desconocida: null', async () => {
  const ctx = contexto(proveedorFalso({ caido: true }));
  const r = await atenderAuth('/api/v1/login', { email: 'f@ejemplo.invalid', password: CLAVE }, ctx);
  assert.equal(r.status, 503);
  assert.equal(r.setCookie, undefined);
  assert.equal(await atenderAuth('/api/v1/auth/otra', {}, ctx), null);
  assert.equal(cookieDeSesion(['a=1']), null);
  assert.equal(COOKIE, '__Host-garmin');
});

test('límites: login por correo, entrada correcta devuelve el intento y el registro cuenta como correo', async () => {
  const p = proveedorFalso();
  const llamadas = [];
  const ctx = { ...contexto(p), limitar: async (accion, clave) => { llamadas.push(['limitar', accion, clave]); return true; },
                correcto: async clave => { llamadas.push(['correcto', clave]); } };
  await atenderAuth('/api/v1/auth/registro', { email: 'g@ejemplo.invalid', password: CLAVE, aviso: 'v1' }, ctx);
  p.cuentas.get('g@ejemplo.invalid').verificado = true;
  await atenderAuth('/api/v1/login', { email: 'g@ejemplo.invalid', password: CLAVE }, ctx);
  assert.deepEqual(llamadas, [['limitar', 'registro', 'g@ejemplo.invalid'], ['limitar', 'login', 'g@ejemplo.invalid'],
                              ['correcto', 'g@ejemplo.invalid']]);
  const bloqueado = await atenderAuth('/api/v1/login', { email: 'g@ejemplo.invalid', password: CLAVE },
                                      { ...ctx, limitar: async () => false });
  assert.equal(bloqueado.status, 429);
  assert.equal(p.llamadas.filter(l => l.ruta === '/auth/sign-in/email').length, 1, 'sin llamar al proveedor');
});
