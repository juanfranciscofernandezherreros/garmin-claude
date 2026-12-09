// Cada respuesta de la API tiene su clase de error y un mensaje en español; las escrituras llevan la cabecera local.
import { describe, expect, it, vi } from 'vitest';
import { crearCliente } from '@/api/client';
import { fuenteConectada } from '@/data/connected';

const respuesta = (estado: number, cuerpo: unknown) =>
  new Response(JSON.stringify(cuerpo), { status: estado, headers: { 'Content-Type': 'application/json' } });
const error = (code: string, message: string) => ({ code, message, request_id: null, field_errors: null });

function fuente(base: (p: Request) => Promise<Response>) {
  const pedidas = vi.fn(base);
  return { pedidas, f: fuenteConectada(undefined, crearCliente(undefined, pedidas)) };
}

describe('escrituras por la API local', () => {
  it('con 200 devuelve lo guardado y usa /api/v1/ con X-Notas', async () => {
    const { f, pedidas } = fuente(() => Promise.resolve(respuesta(200, { id: 1 })));
    await expect(f.notas.crear({ fecha: '2026-12-01', texto: 'inventado' })).resolves.toEqual({ id: 1 });
    const p = pedidas.mock.calls[0]?.[0] as Request;
    expect(p.url).toBe('http://127.0.0.1:5182/api/v1/notas');
    expect(p.method).toBe('POST');
    expect(p.headers.get('X-Notas')).toBe('1');
  });

  it.each([
    [409, 'conflicto', 'conflicto'],
    [422, 'peticion', 'validacion'],
    [400, 'peticion', 'validacion'],
    [404, 'no_existe', 'no_existe'],
    [503, 'sin_base', 'sin_base'],
    [500, 'interno', 'servidor'],
  ])('con %i (%s) el error es «%s» con el mensaje de la API', async (estado, codigo, clase) => {
    const { f, pedidas } = fuente(() => Promise.resolve(respuesta(estado, error(codigo, 'Mensaje inventado'))));
    await expect(f.comidas.borrar(1)).rejects.toMatchObject({ clase, estado, message: 'Mensaje inventado' });
    expect(pedidas).toHaveBeenCalledTimes(1);
  });

  it('sin respuesta (red caída o tiempo agotado) dice que el programa no responde', async () => {
    const { f } = fuente(() => Promise.reject(new TypeError('timeout')));
    await expect(f.notas.listar()).rejects.toMatchObject({ clase: 'sin_programa' });
  });

  it('una consulta cancelada no se presenta como fallo del programa', async () => {
    const { f } = fuente(() => Promise.reject(new DOMException('cancelada', 'AbortError')));
    await expect(f.notas.listar()).rejects.toMatchObject({ name: 'AbortError' });
  });
});
