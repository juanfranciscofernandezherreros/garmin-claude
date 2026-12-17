// @vitest-environment node
import { describe, expect, it, vi } from 'vitest';
import { crearCliente } from '@/api/client';
import { fuenteConectada } from '@/data/connected';
import errores from '../../fixtures/errores.json';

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

  it('solo envía credenciales a la API del mismo origen HTTPS', async () => {
    const nube = 'https://panel.ejemplo.test';
    vi.stubGlobal('window', { location: { protocol: 'https:', origin: nube } });
    try {
      const base = vi.fn<(peticion: Request) => Promise<Response>>(() =>
        Promise.resolve(json(200, { items: [] })),
      );
      await fuenteConectada(nube, crearCliente(nube, base)).notas.listar();
      expect(base.mock.calls[0]?.[0].credentials).toBe('same-origin');
      await fuenteConectada(ORIGEN, crearCliente(ORIGEN, base)).notas.listar();
      expect(base.mock.calls[1]?.[0].credentials).toBe('omit');
    } finally {
      vi.unstubAllGlobals();
    }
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
    await expect(fuente.estado()).rejects.toMatchObject({ clase, message: cuerpo.message });
  });

  it('sin programa detrás, lo dice y no recurre a datos de reserva', async () => {
    const { fuente } = conectada(() => Promise.reject(new TypeError('fetch failed')));
    await expect(fuente.vistas()).rejects.toMatchObject({ clase: 'sin_programa' });
    await expect(fuente.estado()).rejects.toMatchObject({ clase: 'sin_programa' });
  });
});
