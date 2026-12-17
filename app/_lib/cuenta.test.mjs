// Spec 0106, T048: exportar y eliminar en el BFF, con dobles. Sin red ni AWS.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { atenderAuth } from './auth.mjs';
import { completarEliminacion, exigeSesionReciente, sesionSuficiente } from './cuenta.mjs';

const reciente = { session: { createdAt: new Date().toISOString() } };
const vieja = { session: { createdAt: new Date(Date.now() - 11 * 60 * 1000).toISOString() } };

test('exportar y eliminar piden sesión reciente; el resto no', () => {
  assert.ok(exigeSesionReciente('POST', '/api/v1/cuenta/eliminacion'));
  assert.ok(exigeSesionReciente('GET', '/api/v1/cuenta/exportacion'));
  assert.ok(!exigeSesionReciente('GET', '/api/v1/cuenta'));
  assert.ok(sesionSuficiente('POST', '/api/v1/cuenta/exportacion', reciente));
  assert.ok(!sesionSuficiente('POST', '/api/v1/cuenta/exportacion', vieja));
  assert.ok(!sesionSuficiente('POST', '/api/v1/cuenta/eliminacion', {}));
  assert.ok(sesionSuficiente('GET', '/api/v1/notas', vieja));
});

test('eliminación: solo se finaliza si el proveedor confirma; si no, queda pendiente', async () => {
  const vistas = [];
  const transaccion = async c => { vistas.push(c); return [{ fase: 'completada' }]; };
  const ok = { proveedor: async () => ({ status: 200 }), transaccion };
  assert.equal(await completarEliminacion(ok, 'cookie', 'sujeto_1'), 'completada');
  assert.deepEqual(vistas[0][1][1], ['sujeto_1']);
  assert.deepEqual(vistas[0][0], ['SET LOCAL ROLE garmin_puente', []]);
  for (const proveedor of [async () => ({ status: 403 }), async () => { throw new Error('caído'); }]) {
    vistas.length = 0;
    assert.equal(await completarEliminacion({ proveedor, transaccion }, 'cookie', 's'), 'proveedor_pendiente');
    assert.equal(vistas.length, 0, 'sin finalizar si el proveedor no lo confirma');
  }
  const datos = { proveedor: async () => ({ status: 200 }), transaccion: async () => [{ fase: 'datos_pendientes' }] };
  assert.equal(await completarEliminacion(datos, 'cookie', 's'), 'proveedor_pendiente');
  const caida = { proveedor: async () => ({ status: 200 }), transaccion: async () => { throw new Error('x'); } };
  assert.equal(await completarEliminacion(caida, 'cookie', 's'), 'proveedor_pendiente');
});

test('una cuenta «borrando» que vuelve a entrar termina su eliminación y no recibe sesión', async () => {
  const proveedor = async ruta => {
    if (ruta === '/auth/sign-in/email') return { status: 200, datos: {}, setCookies: ['better-auth.session_token=t1'] };
    if (ruta === '/auth/get-session') {
      return { status: 200, datos: { user: { id: 'sujeto_b', email: 'b@ejemplo.invalid', emailVerified: true } } };
    }
    return { status: 200, datos: {} };
  };
  const reanudadas = [];
  const ctx = { proveedor, origen: 'https://x.invalid',
                admitir: async () => ({ userId: 7, estado: 'borrando', rol: 'usuario', resultado: 'existente' }),
                reanudarBorrado: async (cookie, sujeto) => { reanudadas.push([cookie, sujeto]); return 'completada'; } };
  const r = await atenderAuth('/api/v1/login', { email: 'b@ejemplo.invalid', password: 'clave larga de prueba' }, ctx);
  assert.equal(r.status, 410);
  assert.equal(r.setCookie, undefined);
  assert.deepEqual(reanudadas, [['better-auth.session_token=t1', 'sujeto_b']]);
  const pendiente = await atenderAuth('/api/v1/login', { email: 'b@ejemplo.invalid', password: 'clave larga de prueba' },
                                      { ...ctx, reanudarBorrado: async () => 'proveedor_pendiente' });
  assert.equal(pendiente.status, 503);
});
