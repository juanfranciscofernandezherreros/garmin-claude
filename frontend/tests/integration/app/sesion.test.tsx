// Spec 0106 (T034): al caducar o cerrarse la sesión no queda nada de ella en memoria.
import { QueryClient } from '@tanstack/react-query';
import { describe, expect, it, vi } from 'vitest';
import { ApiError } from '@/api/errors';
import { crearFetchConEtag } from '@/api/etagCache';
import { crearQueryClient, salirDeLaSesion } from '@/app/providers';

describe('sesión', () => {
  it('salir vacía las consultas y vuelve a la entrada', async () => {
    const cliente = new QueryClient();
    cliente.setQueryData(['vistas'], { de: 'A' });
    const ir = vi.fn();
    salirDeLaSesion(cliente, ir);
    expect(cliente.getQueryData(['vistas'])).toBeUndefined();
    expect(ir).toHaveBeenCalledWith('/');
  });

  it('un 401 no se reintenta', () => {
    const cliente = crearQueryClient();
    const reintentar = cliente.getDefaultOptions().queries?.retry as (n: number, e: unknown) => boolean;
    expect(reintentar(0, new ApiError('servidor', 'x', { estado: 401 }))).toBe(false);
    expect(reintentar(0, new ApiError('servidor', 'x', { estado: 503 }))).toBe(true);
  });

  it('el ETag de una cuenta no se reutiliza en otra caché', async () => {
    const respuestas = [
      new Response('{"de":"A"}', { status: 200, headers: { etag: '"a"', 'content-type': 'application/json' } }),
      new Response('{"de":"B"}', { status: 200, headers: { etag: '"b"', 'content-type': 'application/json' } }),
    ];
    const base = vi.fn((p: Request) => {
      expect(p.headers.get('If-None-Match')).toBeNull();
      return Promise.resolve(respuestas.shift() as Response);
    });
    const deA = crearFetchConEtag(base);
    await deA(new Request('https://panel.ejemplo.invalid/api/v1/estado'));
    const deB = crearFetchConEtag(base); // una carga nueva de la página: caché nueva
    expect(await (await deB(new Request('https://panel.ejemplo.invalid/api/v1/estado'))).json()).toEqual({ de: 'B' });
  });
});
