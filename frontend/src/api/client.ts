// Cliente tipado: API local sin credenciales, sesión HTTPS de la nube en el mismo origen, sin caché.
import createClient from 'openapi-fetch';
import { ApiError, errorDeRespuesta, sinPrograma } from './errors';
import { crearFetchConEtag, type Fetch } from './etagCache';
import type { paths } from './generated/schema';

export const ORIGEN_POR_DEFECTO =
  typeof window !== 'undefined' && window.location.protocol === 'https:'
    ? window.location.origin
    : 'http://127.0.0.1:5182';

export function crearCliente(origen: string = ORIGEN_POR_DEFECTO, base?: Fetch) {
  const baseUrl = origen.replace(/\/+$/, '');
  return createClient<paths>({
    baseUrl,
    headers: { 'X-Notas': '1' },
    cache: 'no-store',
    credentials:
      typeof window !== 'undefined' && window.location.protocol === 'https:' && baseUrl === window.location.origin
        ? 'same-origin'
        : 'omit',
    fetch: crearFetchConEtag(base),
  });
}

export type Cliente = ReturnType<typeof crearCliente>;

type Resultado<T> = { data?: T; error?: unknown; response: Response };

/** Los datos de una llamada, o un ApiError con un mensaje que se puede enseñar. */
export async function datos<T>(llamada: Promise<Resultado<T>>): Promise<T> {
  let r: Resultado<T>;
  try {
    r = await llamada;
  } catch (e) {
    // La cancelación de una consulta no es un fallo del programa
    if (e instanceof DOMException && e.name === 'AbortError') throw e;
    throw new ApiError('sin_programa', sinPrograma());
  }
  if (!r.response.ok) throw errorDeRespuesta(r.response.status, r.error);
  if (r.data === undefined || r.data === null || typeof r.data !== 'object') {
    throw new ApiError('sin_programa', sinPrograma(), { estado: r.response.status });
  }
  return r.data;
}
