// Spec 0106, T041: reservas del BFF con una base de mentira. Sin red ni AWS.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { intentoCorrecto, MOTIVOS, reservarIntento, reservarInvocacion } from './cuotas.mjs';

function base(respuestas) {
  const vistas = [];
  const transaccion = async consultas => {
    vistas.push(consultas);
    const r = respuestas.shift();
    if (r instanceof Error) throw r;
    return r;
  };
  return { transaccion, vistas };
}
const A = { user_id: 2, rol: 'usuario' };
const P = { user_id: 1, rol: 'propietario' };

test('reserva con el rol del puente y libera la plaza en curso una sola vez', async () => {
  const b = base([[{ resultado: 'ok', periodo: 'D2026-12-17' }], [], []]);
  const r = await reservarInvocacion(b.transaccion, A);
  assert.equal(r.ok, true);
  assert.deepEqual(b.vistas[0][0], ['SET LOCAL ROLE garmin_puente', []]);
  assert.deepEqual(b.vistas[0][1][1], [2, false]);
  await r.liberar();
  await r.liberar();
  assert.equal(b.vistas.length, 2);
  assert.deepEqual(b.vistas[1][1][1], [2, 'D2026-12-17']);
});

test('la propietaria reserva (cuenta) y no tiene plaza en curso que liberar', async () => {
  const b = base([[{ resultado: 'ok', periodo: 'D2026-12-17' }]]);
  const r = await reservarInvocacion(b.transaccion, P);
  assert.deepEqual(b.vistas[0][1][1], [1, true]);
  await r.liberar();
  assert.equal(b.vistas.length, 1);
});

test('cerrado, sin evidencia, cupo, respuesta rara o base caída: no se invoca', async () => {
  for (const [respuesta, motivo] of [[[{ resultado: 'cerrado' }], 'cerrado'], [[{ resultado: 'sin_evidencia' }], 'sin_evidencia'],
                                     [[{ resultado: 'cupo' }], 'cupo'], [[{ resultado: 'otro' }], 'cerrado'],
                                     [[], 'cerrado'], [new Error('caída'), 'sin_base']]) {
    const r = await reservarInvocacion(base([respuesta]).transaccion, A);
    assert.deepEqual(r, { ok: false, motivo });
    assert.ok(MOTIVOS[motivo]);
  }
  assert.equal(MOTIVOS.cupo[0], 429);
  assert.equal(MOTIVOS.cerrado[0], 503);
});

test('intentos: el correo se normaliza y va como parámetro; un fallo de la base es «no»', async () => {
  const b = base([[{ ok: true }], [{ ok: false }], new Error('caída'), []]);
  assert.equal(await reservarIntento(b.transaccion, 'registro', ' A@Ejemplo.Invalid '), true);
  assert.deepEqual(b.vistas[0][1][1], ['correo', 'a@ejemplo.invalid']);
  assert.ok(!b.vistas[0][1][0].includes('@'));
  assert.equal(await reservarIntento(b.transaccion, 'login', 'x@ejemplo.invalid'), false);
  assert.equal(await reservarIntento(b.transaccion, 'login', 'x@ejemplo.invalid'), false);
  await intentoCorrecto(b.transaccion, 'X@ejemplo.invalid');
  assert.deepEqual(b.vistas[3][1][1], ['x@ejemplo.invalid']);
});
