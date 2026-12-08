// @vitest-environment node
import { describe, expect, it, vi } from 'vitest';
import { crearCliente } from '@/api/client';
import { fuenteConectada } from '@/data/connected';
import { fuenteSnapshot, leerSnapshot } from '@/data/snapshot';
import errores from '../../fixtures/errores.json';
import dashboard from '../../fixtures/completo/dashboard.json';
import vistas from '../../fixtures/completo/vistas.json';

const ORIGEN = 'http://127.0.0.1:5182';
const json = (estado: number, cuerpo: unknown) =>
  new Response(JSON.stringify(cuerpo), { status: estado, headers: { 'content-type': 'application/json' } });

function conectada(respuesta: () => Promise<Response>) {
  const base = vi.fn<(peticion: Request) => Promise<Response>>(() => respuesta());
  return { base, fuente: fuenteConectada(ORIGEN, crearCliente(ORIGEN, base)) };
}

describe('fuente conectada', () => {
  it('pide a la API local con X-Notas, sin credenciales y con la señal de cancelación', async () => {
    const control = new AbortController();
    const { base, fuente } = conectada(() => Promise.resolve(json(200, { items: [] })));
    await fuente.notas.listar(control.signal);
    const p = base.mock.calls[0]?.[0] as Request;
    expect(p.url).toBe(`${ORIGEN}/api/v1/notas`);
    expect(p.headers.get('X-Notas')).toBe('1');
    expect(p.credentials).toBe('omit');
    control.abort();
    expect(p.signal.aborted).toBe(true);
  });

  it.each([
    ['base_no_disponible', 'sin_base'],
    ['sin_datos', 'sin_datos'],
    ['validacion', 'validacion'],
    ['conflicto', 'conflicto'],
    ['no_existe', 'no_existe'],
    ['interno', 'servidor'],
  ] as const)('el error %s se distingue como %s', async (caso, clase) => {
    const { estado, cuerpo } = errores.casos[caso];
    const { fuente } = conectada(() => Promise.resolve(json(estado, cuerpo)));
    await expect(fuente.dashboard()).rejects.toMatchObject({ clase, message: cuerpo.message });
  });

  it('sin programa detrás, lo dice', async () => {
    const { fuente } = conectada(() => Promise.reject(new TypeError('fetch failed')));
    await expect(fuente.vistas()).rejects.toMatchObject({ clase: 'sin_programa' });
  });
});

describe('fuente sin conexión', () => {
  it('lee lo de dentro sin pedir nada y no escribe ni compara', async () => {
    const red = vi.spyOn(globalThis, 'fetch');
    const f = fuenteSnapshot(leerSnapshot(JSON.stringify({ dashboard: dashboard.cuerpo, vistas: vistas.cuerpo })));
    expect(f.generado).toBe(dashboard.cuerpo.generated_at);
    expect((await f.dashboard()).data.length).toBeGreaterThan(0);
    for (const accion of [
      () => f.comparar(1, 2),
      () => f.sincronizar(),
      () => f.notas.crear({ fecha: '2026-12-08', texto: 'x' }),
      () => f.comidas.borrar(1),
    ]) {
      await expect(accion()).rejects.toMatchObject({ clase: 'sin_conexion_snapshot', message: 'Requiere conexión' });
    }
    expect(red).not.toHaveBeenCalled();
  });

  it('un snapshot incompleto no se acepta', () => {
    expect(() => leerSnapshot('{"dashboard":{}}')).toThrow(/incompleto/);
  });
});
