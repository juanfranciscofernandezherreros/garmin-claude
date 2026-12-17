// Spec 0106, T016 y T017: puente de identidad y evento v2, con una base de mentira. Sin red ni AWS.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { admitir, identidadActiva, propietarioMcp } from './identidades.mjs';
import { configurado, eventoPanel } from './panel.mjs';

function base(filas) {
  const vistas = [];
  const transaccion = async consultas => { vistas.push(consultas); return filas; };
  return { transaccion, vistas };
}

test('admitir pasa el sujeto y la verificación como parámetros, con el rol del puente', async () => {
  const b = base([{ user_id: '2', estado: 'activo', propietario: false, resultado: 'creada' }]);
  const r = await admitir(b.transaccion, 'sujeto_A-1', true);
  assert.deepEqual(r, { userId: 2, estado: 'activo', rol: 'usuario', resultado: 'creada' });
  assert.deepEqual(b.vistas[0][0], ['SET LOCAL ROLE garmin_puente', []]);
  assert.deepEqual(b.vistas[0][1][1], ['sujeto_A-1', true]);
  assert.ok(!b.vistas[0][1][0].includes('sujeto_A-1'));
  assert.deepEqual(identidadActiva(r), { user_id: 2, rol: 'usuario' });
});

test('identidad inválida, sin verificar, cerrada, cupo, suspendida o borrando: sin identidad', async () => {
  const nada = base([]);
  for (const sujeto of ['', 'a b', "x'; DROP", 'é', null, 'x'.repeat(256)]) {
    assert.deepEqual(await admitir(nada.transaccion, sujeto, true), { resultado: 'no_valida' });
  }
  assert.equal(nada.vistas.length, 0);
  for (const fila of [{ user_id: null, estado: null, propietario: false, resultado: 'no_verificada' },
                      { user_id: null, estado: null, propietario: false, resultado: 'cerrada' },
                      { user_id: null, estado: null, propietario: false, resultado: 'cupo' },
                      { user_id: null, estado: null, propietario: false, resultado: 'suprimida' },
                      { user_id: 5, estado: 'suspendido', propietario: false, resultado: 'existente' },
                      { user_id: 7, estado: 'borrando', propietario: false, resultado: 'existente' }]) {
    assert.equal(identidadActiva(await admitir(base([fila]).transaccion, 'sujeto', true)), null, fila.resultado);
  }
  const solo = base([{ user_id: 1, estado: 'activo', propietario: false, resultado: 'existente' }]);
  await admitir(solo.transaccion, 'sujeto', 'true');  // un texto no es «verificado»
  assert.equal(solo.vistas[0][1][1][1], false);
  await assert.rejects(admitir(base([{ resultado: 'otra' }]).transaccion, 'sujeto', true));
});

test('MCP: identidad explícita de la única cuenta propietaria o ninguna', async () => {
  assert.deepEqual(await propietarioMcp(base([{ user_id: 1 }]).transaccion), { user_id: 1, rol: 'propietario' });
  assert.equal(await propietarioMcp(base([{ user_id: null }]).transaccion), null);
});

test('evento v2: identidad del servidor, request_id aleatorio y sin campos del cliente', () => {
  const a = eventoPanel({ user_id: 2, rol: 'usuario', email: 'x' }, 'web', { method: 'GET', path: '/api/v1/notas' });
  const b = eventoPanel({ user_id: 2, rol: 'usuario' }, 'web', { method: 'GET', path: '/api/v1/notas' });
  assert.deepEqual(a.identidad, { user_id: 2, rol: 'usuario' });
  assert.equal(a.version, 2);
  assert.match(a.request_id, /^[0-9a-f]{32}$/);
  assert.notEqual(a.request_id, b.request_id);
  for (const malo of [null, {}, { user_id: '2', rol: 'usuario' }, { user_id: 0, rol: 'usuario' },
                      { user_id: 2, rol: 'admin' }, { user_id: 2.5, rol: 'usuario' }]) {
    assert.throws(() => eventoPanel(malo, 'web', {}));
  }
  assert.throws(() => eventoPanel({ user_id: 2, rol: 'usuario' }, 'cli', {}));
});

test('la cuenta ordinaria solo usa la función pública; sin ella, ninguna', () => {
  const antes = { ...process.env };
  try {
    process.env.AMPLIFY_BACKEND_BRANCH_ARN = 'arn:aws:amplifygen3:eu-west-1:123456789012:app/a/environment/e/branch/b';
    process.env.GARMIN_LAMBDA_PANEL = 'garmin-claude-panel';
    delete process.env.GARMIN_LAMBDA_PANEL_PUBLICO;
    assert.equal(configurado('propietario').funcion, 'garmin-claude-panel');
    assert.equal(configurado('usuario'), null);
    process.env.GARMIN_LAMBDA_PANEL_PUBLICO = 'garmin-claude-panel-publico';
    assert.equal(configurado('usuario').funcion, 'garmin-claude-panel-publico');
  } finally {
    for (const k of ['AMPLIFY_BACKEND_BRANCH_ARN', 'GARMIN_LAMBDA_PANEL', 'GARMIN_LAMBDA_PANEL_PUBLICO']) {
      if (k in antes) process.env[k] = antes[k]; else delete process.env[k];
    }
  }
});
