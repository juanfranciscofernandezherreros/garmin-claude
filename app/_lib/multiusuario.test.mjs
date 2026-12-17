import { test } from 'node:test';
import assert from 'node:assert/strict';
import { escenario } from './multiusuario.fixtures.mjs';

test('sesión de proveedor y estado interno son independientes', async () => {
  const e = escenario();
  for (const nombre of ['revocada', 'anónima', 'constructor']) assert.equal(await e.auth(nombre), null);
  assert.equal((await e.auth('sinVerificar')).user.emailVerified, false);
  assert.equal((await e.auth('suspendida')).user.emailVerified, true);
  assert.equal(e.cuentas.borrando.estado, 'borrando');
  for (const fn of [e.lambda, e.garmin, e.ia]) await assert.rejects(fn(), /inesperada/);
  assert.deepEqual(e.llamadas, ['Lambda', 'Garmin', 'IA']);
  assert.deepEqual(escenario().llamadas, []);
});
