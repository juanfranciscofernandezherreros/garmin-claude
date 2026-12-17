// Llamadas al proveedor de autenticación de Amplify desde el servidor (spec 0106, T022). Sin redirecciones, sin caché
// y sin registrar nada: ni el cuerpo (lleva contraseñas o enlaces), ni las cookies, ni la respuesta.
export function proveedorAmplify(entorno = process.env, pedir = fetch) {
  return async function proveedor(ruta, { method = 'GET', body, cookie } = {}) {
    const base = new URL(entorno.AMPLIFY_BACKEND_URL);
    const headers = { origin: base.origin, apikey: entorno.AMPLIFY_BACKEND_PUBLISHABLE_KEY,
                      'content-type': 'application/json' };
    if (cookie) headers.cookie = cookie;
    const r = await pedir(new URL(ruta, base), { method, headers, cache: 'no-store', redirect: 'error',
                                                body: body === undefined ? undefined : JSON.stringify(body) });
    let datos = null;
    try {
      datos = await r.json();
    } catch {
      datos = null;
    }
    return { status: r.status, datos, setCookies: r.headers.getSetCookie?.() ?? [] };
  };
}
