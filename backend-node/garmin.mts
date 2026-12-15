// Solo servidor. Una instancia por propietario, sin persistir tokens.
const host = "https://personal.connectapi.garmin.com";
const endpoint =
  host + "/personalapitoken-service/personal-api/personal-api-key/token";

export function clienteGarmin(
  enviar: typeof fetch = fetch,
  clave = () => process.env.GARMIN_PERSONAL_API_KEY,
) {
  let sesion: Promise<{ token: string; hasta: number }> | undefined;

  async function solicitar(url: URL, authorization: string, method: string) {
    try {
      return await enviar(url, {
        method,
        headers: { authorization, accept: "application/json" },
        redirect: "error",
        signal: AbortSignal.timeout(15000),
        cache: "no-store",
      });
    } catch {
      throw new Error("No se pudo contactar con Garmin.");
    }
  }

  async function iniciar() {
    const key = clave()?.trim();
    if (!key) throw new Error("Falta configurar Garmin en el servidor.");
    const res = await solicitar(new URL(endpoint), "ApiKey " + key, "POST");
    if (!res.ok)
      throw new Error("Garmin rechazó la sesión (" + res.status + ").");
    const data = res.headers.get("content-type")?.toLowerCase().startsWith("text/plain")
      ? { access_token: (await res.text()).trim() }
      : await res.json().catch(() => null);
    const token = data?.access_token ?? data?.accessToken;
    if (typeof token !== "string" || !/^[\w.~-]+$/.test(token))
      throw new Error("Respuesta de sesión no válida.");
    const segundos = Number(data.expires_in ?? data.expiresIn ?? 86400);
    return {
      token,
      hasta: Date.now() + 1000 * Math.max(0, Math.min(86400, segundos) - 60),
    };
  }

  return async function leer(ruta: string) {
    const url = new URL(ruta, host);
    if (
      url.origin !== host ||
      url.username ||
      url.password ||
      !ruta.startsWith("/") ||
      ruta.startsWith("//")
    )
      throw new Error("Destino de Garmin no permitido.");
    for (let intento = 0; intento < 2; intento++) {
      const actual = (sesion ??= iniciar());
      const credencial = await actual.catch((error) => {
        if (sesion === actual) sesion = undefined;
        throw error;
      });
      if (!(credencial.hasta > Date.now()) && !intento) {
        if (sesion === actual) sesion = undefined;
        continue;
      }
      const res = await solicitar(url, "Bearer " + credencial.token, "GET");
      if (res.status === 401) {
        if (sesion === actual) sesion = undefined;
        if (!intento) continue;
      }
      if (!res.ok)
        throw new Error("Consulta de Garmin fallida (" + res.status + ").");
      return res.json().catch(() => {
        throw new Error("Respuesta de Garmin no válida.");
      });
    }
    throw new Error("Sesión de Garmin agotada.");
  };
}
