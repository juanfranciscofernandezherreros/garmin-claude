import { apuntes, ErrorApunte } from "./apuntes.mts";
import { redondear1 } from "./python.mts";
import type { sincronizador } from "./sync.mts";

type Consulta = Parameters<typeof apuntes>[0];
type Sesion = (peticion: Request) => Promise<number | null>;

function respuesta(datos: unknown, status = 200) {
  return Response.json(datos, {
    status,
    headers: {
      "Cache-Control": "no-store",
      "X-Content-Type-Options": "nosniff",
    },
  });
}
// Misma forma que ApiError de FastAPI: los cuatro campos siempre presentes.
function error(status: number, code: string, message: string) {
  return respuesta({ code, message, request_id: null, field_errors: null }, status);
}
async function cuerpo(req: Request) {
  const lector = req.body?.getReader();
  if (!lector) throw new ErrorApunte(422, "Datos no válidos.");
  const bytes = new Uint8Array(20000);
  let n = 0;
  while (true) {
    const { value, done } = await lector.read();
    if (done) break;
    if (n + value.length > bytes.length) {
      await lector.cancel();
      throw new ErrorApunte(400, "Petición vacía o demasiado grande.");
    }
    bytes.set(value, n);
    n += value.length;
  }
  try {
    return JSON.parse(
      new TextDecoder("utf-8", { fatal: true }).decode(bytes.subarray(0, n)),
    );
  } catch {
    throw new ErrorApunte(422, "Datos no válidos.");
  }
}

// La sesión verificada y el origen canónico proceden del servidor.
export function api(
  sql: Consulta,
  sesion: Sesion,
  origen: string,
  sincronizar?: ReturnType<typeof sincronizador>,
) {
  return async (req: Request) => {
    try {
      const url = new URL(req.url);
      const metodo = req.method;
      if (url.pathname === "/api/v1/health" && metodo === "GET")
        return respuesta({ status: "ok", api_version: "v1" });
      const fuente = req.headers.get("origin");
      if (
        url.origin !== origen ||
        req.headers.get("x-notas") !== "1" ||
        ((metodo !== "GET" || fuente !== null) && fuente !== origen)
      )
        return error(403, "prohibido", "Acceso denegado.");
      const u = await sesion(req);
      if (!u || !Number.isSafeInteger(u) || u < 1)
        return error(403, "prohibido", "Acceso denegado.");
      const hoy = new Intl.DateTimeFormat("sv-SE", {
        timeZone: "Europe/Madrid",
      }).format(new Date());
      if (url.pathname === "/api/v1/sync") {
        if (metodo !== "POST")
          return error(405, "peticion", "Operación no válida.");
        const entrada = req.body ? await cuerpo(req) : {};
        if (
          !entrada ||
          typeof entrada !== "object" ||
          Array.isArray(entrada) ||
          Object.keys(entrada).length
        )
          return error(422, "validacion", "Datos no válidos.");
        if (sincronizar) {
          try {
            return respuesta(await sincronizar(sql, u, hoy));
          } catch {
            /* No enviar al navegador datos ni errores del proveedor. */
          }
        }
        return error(503, "sin_sincronizar", "No se pudo sincronizar Garmin.");
      }
      const ruta = /^\/api\/v1\/(notas|comidas|peso)(?:\/([^/]+))?$/.exec(
        url.pathname,
      );
      if (!ruta) return error(404, "peticion", "No existe.");
      const [, tipo, id] = ruta;
      if (tipo === "peso") {
        if (!id && metodo === "GET") {
          const items = await sql(
            "SELECT CAST(fecha AS TEXT) AS fecha, origen, kg FROM garmin.pesos WHERE user_id=$1 ORDER BY fecha, origen",
            [u],
          );
          return respuesta({
            items: items.map((f) => ({ ...f, kg: Number(f.kg) })),
          });
        }
        if (id && (metodo === "PUT" || metodo === "DELETE")) {
          // FastAPI valida el cuerpo (422) antes de que el servicio mire la fecha (400).
          const body = metodo === "PUT" ? await cuerpo(req) : null;
          if (
            metodo === "PUT" &&
            (typeof body?.kg !== "number" || Object.keys(body).length !== 1)
          )
            return error(422, "validacion", "Datos no válidos.");
          if (
            !/^\d{4}-\d\d-\d\d$/.test(id) ||
            id.startsWith("0000") ||
            !Number.isFinite(Date.parse(id)) ||
            new Date(id).toISOString().slice(0, 10) !== id
          )
            return error(400, "regla", "La fecha no es válida.");
          if (metodo === "DELETE") {
            const filas = await sql(
              "DELETE FROM garmin.pesos WHERE user_id=$1 AND fecha=$2 AND origen='manual' RETURNING fecha",
              [u, id],
            );
            return filas.length
              ? respuesta({ fecha: id })
              : error(404, "no_existe", "No hay ningún pesaje a mano ese día.");
          }
          if (id > hoy)
            return error(
              400,
              "regla",
              "No se apunta un peso de un día que no ha llegado.",
            );
          const kg = redondear1(body.kg);
          if (!(kg >= 30 && kg <= 250))
            return error(400, "regla", "El peso debe estar entre 30 y 250 kg.");
          await sql(
            "INSERT INTO garmin.pesos(user_id,fecha,origen,kg) VALUES ($1,$2,'manual',$3) ON CONFLICT(user_id,fecha,origen) DO UPDATE SET kg=EXCLUDED.kg, actualizado=CURRENT_TIMESTAMP",
            [u, id, kg],
          );
          return respuesta({ fecha: id, origen: "manual", kg });
        }
      } else {
        const repo = apuntes(
          sql,
          u,
          tipo === "notas" ? "notas" : "comidas",
          hoy,
        );
        if (!id && metodo === "GET") return respuesta(await repo.listar());
        if (!id && metodo === "POST")
          return respuesta(await repo.crear(await cuerpo(req)));
        // Como Path(ge=0, le=999_999_999_999_999) de FastAPI: 422 antes de leer el cuerpo.
        if (id && (!/^\d+$/.test(id) || Number(id) > 999_999_999_999_999))
          return error(422, "validacion", "Datos no válidos.");
        if (id && metodo === "PATCH")
          return respuesta(await repo.cambiar(Number(id), await cuerpo(req)));
        if (id && metodo === "DELETE")
          return respuesta(await repo.borrar(Number(id)));
      }
      return error(405, "peticion", "Operación no válida.");
    } catch (e) {
      if (e instanceof ErrorApunte)
        return error(
          e.estado,
          e.estado === 404
            ? "no_existe"
            : e.estado === 422
              ? "validacion"
              : "regla",
          e.message,
        );
      return error(500, "interno", "No se ha podido completar.");
    }
  };
}
