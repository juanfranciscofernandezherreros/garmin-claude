// Spec 0106, T018 y T036: lista positiva del BFF. Sin red ni AWS.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { autorizar, OPERACIONES, rutaCanonica } from './autorizacion.mjs';

test('las operaciones de la API (34 + 5 del borrador + 6 de la cuenta + 1 de la spec 0107); plan-garmin no está en la nube', () => {
  assert.equal(OPERACIONES.length, 46);
  assert.ok(!OPERACIONES.some(([, ruta]) => ruta.includes('plan-garmin')));
  assert.ok(Object.isFrozen(OPERACIONES) && OPERACIONES.every(o => Object.isFrozen(o) && Object.isFrozen(o[2])));
});

test('usuario ordinario: datos propios sí, integraciones del propietario no', () => {
  for (const [m, r] of [['GET', '/api/v1/vistas'], ['POST', '/api/v1/notas'], ['PATCH', '/api/v1/notas/12'],
                        ['PUT', '/api/v1/peso/2026-12-01'], ['GET', '/api/v1/vistas/actividad/900001'],
                        ['PUT', '/api/v1/plan/dias/2026-12-01'], ['GET', '/api/v1/recalculo']]) {
    assert.ok(autorizar(m, r, 'usuario'), `${m} ${r}`);
  }
  for (const [m, r] of [['POST', '/api/v1/sync'], ['POST', '/api/v1/entrenamientos-pdf/interpretar'],
                        ['GET', '/api/v1/entrenamientos-pdf/publicaciones'], ['POST', '/api/v1/recalculo'],
                        ['POST', '/api/v1/entrenamientos-pdf/publicaciones/abc/programar'],
                        ['POST', '/api/v1/plan-garmin/sincronizacion']]) {
    assert.ok(!autorizar(m, r, 'usuario'), `${m} ${r}`);
  }
  assert.ok(autorizar('POST', '/api/v1/sync', 'propietario'));
  assert.ok(!autorizar('POST', '/api/v1/plan-garmin/sincronizacion', 'propietario'));
});

test('rutas no canónicas, alias codificados, métodos y roles inventados se deniegan', () => {
  for (const r of ['/api/v1/notas/', '/api/v1//notas', '/api/v1/../v1/notas', '/api/v1/./notas', '/api/v1/notas%2F1',
                   '/api/v1/vistas/actividad/1%2f2', '/api/v1/notas\\1', '/api/v1/notas%00', '/api/v1/no-existe',
                   '/api/v1/docs', '/api/v1/openapi.json', '/otra/notas', '/api/v1/notas/1 2']) {
    assert.ok(!autorizar('GET', r, 'propietario'), r);
  }
  assert.ok(!rutaCanonica(undefined));
  for (const rol of ['admin', 'ROLE_OWNER', '', undefined]) assert.ok(!autorizar('GET', '/api/v1/notas', rol));
  for (const m of ['TRACE', 'get', 'HEAD', 'OPTIONS']) assert.ok(!autorizar(m, '/api/v1/notas', 'propietario'));
});

test('MCP: solo lectura del propietario y solo su lista', () => {
  assert.ok(autorizar('GET', '/api/v1/notas', 'propietario', 'mcp'));
  assert.ok(!autorizar('GET', '/api/v1/notas', 'usuario', 'mcp'));
  assert.ok(!autorizar('POST', '/api/v1/notas', 'propietario', 'mcp'));
  assert.ok(!autorizar('GET', '/api/v1/dashboard', 'propietario', 'mcp'));
  assert.ok(!autorizar('GET', '/api/v1/notas', 'propietario', 'cli'));
});
