// @vitest-environment node
import { describe, expect, it, vi } from 'vitest';
import { crearFetchConEtag } from '@/api/etagCache';

const URL_ = 'http://127.0.0.1:5182/api/v1/dashboard';
const ok = (cuerpo: string, etag: string) =>
  new Response(cuerpo, { status: 200, headers: { etag, 'content-type': 'application/json' } });
const sinCambios = () => new Response(null, { status: 304 });

function montar(...respuestas: Response[]) {
  const base = vi.fn<(peticion: Request) => Promise<Response>>(() => Promise.resolve(respuestas.shift() as Response));
  const pedir = crearFetchConEtag(base);
  const validador = (i: number) => base.mock.calls[i]?.[0].headers.get('If-None-Match');
  return { base, pedir, validador };
}

describe('ETag', () => {
  it('con 200 guarda cuerpo y validador, y ante 304 devuelve el cuerpo guardado', async () => {
    const { pedir, validador } = montar(ok('{"a":1}', '"v1"'), sinCambios());
    await pedir(new Request(URL_));
    const segunda = await pedir(new Request(URL_));
    expect(validador(0)).toBeNull();
    expect(validador(1)).toBe('"v1"');
    expect(segunda.status).toBe(200);
    expect(await segunda.json()).toEqual({ a: 1 });
  });

  it('ante 304 con la caché vacía repite la petición sin validador', async () => {
    const { base, pedir, validador } = montar(sinCambios(), ok('{"a":2}', '"v2"'));
    const r = await pedir(new Request(URL_));
    expect(base).toHaveBeenCalledTimes(2);
    expect(validador(1)).toBeNull();
    expect(await r.json()).toEqual({ a: 2 });
  });

  it('al revalidar con datos nuevos sustituye lo guardado', async () => {
    const { pedir, validador } = montar(ok('{"a":1}', '"v1"'), ok('{"a":3}', '"v3"'), sinCambios());
    await pedir(new Request(URL_));
    await pedir(new Request(`${URL_}?fresco=true`));
    const r = await pedir(new Request(URL_));
    expect(validador(2)).toBe('"v3"');
    expect(await r.json()).toEqual({ a: 3 });
  });

  it('no toca las escrituras', async () => {
    const { pedir, validador } = montar(ok('{}', '"v1"'), ok('{}', '"v1"'));
    await pedir(new Request(URL_));
    await pedir(new Request(URL_, { method: 'POST' }));
    expect(validador(1)).toBeNull();
  });
});
