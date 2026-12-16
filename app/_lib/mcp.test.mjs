// Pruebas del conector MCP (spec 0104): `node --test app/_lib/`. Datos sintéticos, sin red.
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { HERRAMIENTAS, LIMITE_TEXTO, VERSIONES, atender } from './mcp.mjs';

const json = (status, datos) => ({ status, body: Buffer.from(JSON.stringify(datos)) });
function lector(respuestas = {}) {
  const pedidas = [];
  const leer = async (ruta, query) => {
    pedidas.push([ruta, query]);
    return respuestas[ruta] ?? json(200, { ok: true });
  };
  return { leer, pedidas };
}
const llamada = (name, args, id = 1) => ({ jsonrpc: '2.0', id, method: 'tools/call', params: { name, arguments: args } });

test('initialize negocia la versión y anuncia herramientas', async () => {
  for (const [pedida, esperada] of [['2025-03-26', '2025-03-26'], ['1999-01-01', VERSIONES[0]]]) {
    const r = await atender({ jsonrpc: '2.0', id: 1, method: 'initialize', params: { protocolVersion: pedida } });
    assert.equal(r.cuerpo.result.protocolVersion, esperada);
    assert.ok(r.cuerpo.result.capabilities.tools);
    assert.equal(r.cuerpo.result.serverInfo.name, 'garmin-nube');
  }
});

test('las notificaciones y las respuestas del cliente dan 202 sin leer nada', async () => {
  const { leer, pedidas } = lector();
  assert.deepEqual(await atender({ jsonrpc: '2.0', method: 'notifications/initialized' }, leer), { status: 202 });
  assert.deepEqual(await atender({ jsonrpc: '2.0', id: 5, result: {} }, leer), { status: 202 });
  assert.equal(pedidas.length, 0);
});

test('tools/list da solo herramientas de lectura', async () => {
  const r = await atender({ jsonrpc: '2.0', id: 'a', method: 'tools/list' });
  const nombres = r.cuerpo.result.tools.map((t) => t.name);
  assert.deepEqual(nombres, HERRAMIENTAS.map((h) => h.name));
  assert.ok(r.cuerpo.result.tools.every((t) => t.annotations.readOnlyHint && t.inputSchema.type === 'object'));
  assert.ok(HERRAMIENTAS.every((h) => h.ruta({ id: 1, a: 1, b: 2 })[0].startsWith('/api/v1/')));
});

test('cada herramienta pide su ruta GET', async () => {
  const { leer, pedidas } = lector();
  await atender(llamada('estado', {}), leer);
  await atender(llamada('actividad', { id: 123 }), leer);
  await atender(llamada('comparar', { a: '1', b: 2 }), leer);
  assert.deepEqual(pedidas, [['/api/v1/estado', ''], ['/api/v1/vistas/actividad/123', ''], ['/api/v1/comparacion', 'a=1&b=2']]);
});

test('vistas sin pestaña da la lista; con pestaña, solo esa', async () => {
  const { leer } = lector({ '/api/v1/vistas': json(200, { today: '2026-12-16', generated_at: 'x',
                                                           views: { hoy: { km: 5 }, plan: { s: 1 } } }) });
  const lista = await atender(llamada('vistas', {}), leer);
  assert.deepEqual(JSON.parse(lista.cuerpo.result.content[0].text).pestanas, ['hoy', 'plan']);
  const hoy = await atender(llamada('vistas', { pestana: 'hoy' }), leer);
  assert.deepEqual(JSON.parse(hoy.cuerpo.result.content[0].text), { km: 5 });
  const falta = await atender(llamada('vistas', { pestana: 'nada' }), leer);
  assert.equal(falta.cuerpo.result.isError, true);
});

test('argumentos no válidos o herramienta desconocida: error sin leer nada', async () => {
  const { leer, pedidas } = lector();
  for (const m of [llamada('actividad', { id: -1 }), llamada('actividad', {}), llamada('actividad', { id: '1; DROP' }),
                   llamada('estado', { sql: 'select 1' }), llamada('vistas', { pestana: '../x' }),
                   llamada('borrar', {}), llamada('estado', [])]) {
    const r = await atender(m, leer);
    assert.equal(r.cuerpo.error.code, -32602, JSON.stringify(m));
  }
  assert.equal(pedidas.length, 0);
});

test('errores de la API y del servicio salen como isError con mensaje fijo', async () => {
  const no = await atender(llamada('actividad', { id: 9 }), lector({ '/api/v1/vistas/actividad/9':
    json(404, { code: 'no_existe', message: 'Esa actividad no existe.' }) }).leer);
  assert.deepEqual(no.cuerpo.result, { content: [{ type: 'text', text: 'Esa actividad no existe.' }], isError: true });
  for (const leer of [async () => null, async () => { throw new Error('detalle interno'); },
                      async () => ({ status: 500, body: Buffer.from('Traceback secreto') })]) {
    const r = await atender(llamada('estado', {}), leer);
    assert.equal(r.cuerpo.result.isError, true);
    assert.equal(r.cuerpo.result.content[0].text, 'No se pudo conectar con el servicio privado.');
  }
});

test('una respuesta demasiado grande pide filtrar', async () => {
  const r = await atender(llamada('plan', {}), lector({ '/api/v1/plan': json(200, { x: 'a'.repeat(LIMITE_TEXTO) }) }).leer);
  assert.equal(r.cuerpo.result.isError, true);
});

test('mensajes mal formados y métodos desconocidos', async () => {
  assert.equal((await atender([{ jsonrpc: '2.0', id: 1, method: 'ping' }])).cuerpo.error.code, -32600);
  assert.equal((await atender({ id: 1, method: 'ping' })).cuerpo.error.code, -32600);
  assert.equal((await atender({ jsonrpc: '2.0', id: {}, method: 'ping' })).cuerpo.error.code, -32600);
  assert.equal((await atender({ jsonrpc: '2.0', id: 1, method: 'resources/list' })).cuerpo.error.code, -32601);
  assert.deepEqual((await atender({ jsonrpc: '2.0', id: 2, method: 'ping' })).cuerpo.result, {});
});
