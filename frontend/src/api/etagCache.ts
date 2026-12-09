// ETag e If-None-Match por recurso (FR-005): ante un 304 se devuelve el cuerpo guardado, nunca uno vacío.
type Entrada = { etag: string; cuerpo: string; tipo: string };

export type Fetch = (peticion: Request) => Promise<Response>;

export function crearFetchConEtag(base: Fetch = (p) => fetch(p), cache = new Map<string, Entrada>()): Fetch {
  return async (peticion) => {
    if (peticion.method !== 'GET') return base(peticion);
    const url = new URL(peticion.url);
    url.searchParams.delete('fresco');
    const clave = url.toString();
    const guardada = cache.get(clave);

    const condicionada = new Request(peticion);
    if (guardada) condicionada.headers.set('If-None-Match', guardada.etag);
    let respuesta = await base(condicionada);

    if (respuesta.status === 304) {
      if (guardada) {
        return new Response(guardada.cuerpo, {
          status: 200,
          headers: { 'content-type': guardada.tipo, etag: guardada.etag },
        });
      }
      // 304 sin nada guardado: se repite la petición sin validador
      respuesta = await base(new Request(peticion));
    }

    const etag = respuesta.headers.get('etag');
    if (respuesta.ok && etag) {
      cache.set(clave, {
        etag,
        cuerpo: await respuesta.clone().text(),
        tipo: respuesta.headers.get('content-type') ?? 'application/json',
      });
    }
    return respuesta;
  };
}
