import { clienteGarmin } from "./garmin.mts";
import type { apuntes } from "./apuntes.mts";

type Consulta = Parameters<typeof apuntes>[0];

// Una sentencia mantiene atómicos ambos cambios. No toca detalles ni borra históricos.
export const guardarDia = `
WITH cambios AS (
 INSERT INTO garmin.actividades AS a
 (user_id,id,inicio,tipo,nombre,distancia_m,duracion_s,fc_media,calorias,datos)
 SELECT $1::bigint,(j->>'activityId')::bigint,(j->>'startTimeLocal')::timestamp,
 j#>>'{activityType,typeKey}',j->>'activityName',(j->>'distance')::float8,
 (j->>'duration')::float8,(j->>'averageHR')::float8,(j->>'calories')::float8,j
 FROM jsonb_array_elements($3::jsonb) AS j
 ON CONFLICT(id) DO UPDATE SET inicio=excluded.inicio,tipo=excluded.tipo,
 nombre=excluded.nombre,distancia_m=excluded.distancia_m,duracion_s=excluded.duracion_s,
 fc_media=excluded.fc_media,calorias=excluded.calorias,datos=excluded.datos,actualizado=now()
 WHERE a.user_id=excluded.user_id RETURNING id
)
INSERT INTO garmin.diario(user_id,fecha,tipo,datos)
VALUES($1::bigint,$2::date,'stats',$4::jsonb)
ON CONFLICT(user_id,fecha,tipo) DO UPDATE SET datos=excluded.datos,actualizado=now()
RETURNING (SELECT count(*)::int FROM cambios) AS cantidad`;

export function sincronizador(propietario: number, leer = clienteGarmin()) {
  return async (sql: Consulta, usuario: number, fecha: string) => {
    if (
      usuario !== propietario ||
      !Number.isSafeInteger(usuario) ||
      usuario < 1
    )
      throw Error("Sin permiso");
    const actividades = new Map<number, unknown>();
    for (let start = 0; ;) {
      if (start >= 500) throw Error("Paginación excesiva");
      const params = new URLSearchParams({
        start: String(start),
        limit: "50",
        startDate: fecha,
        endDate: fecha,
      });
      const lote = await leer(
        "/activitylist-service/activities/search/activities?" + params,
      );
      if (!Array.isArray(lote) || lote.length > 50)
        throw Error("Formato de actividades");
      for (const a of lote) {
        if (
          !Number.isSafeInteger(a?.activityId) ||
          a.activityId <= 0 ||
          typeof a.startTimeLocal !== "string" ||
          a.startTimeLocal.slice(0, 10) !== fecha ||
          actividades.has(a.activityId)
        )
          throw Error("Actividad inválida");
        actividades.set(a.activityId, a);
      }
      if (lote.length < 50) break;
      start += lote.length;
    }
    const diario = await leer(
      "/usersummary-service/usersummary/daily?calendarDate=" + fecha,
    );
    if (
      !diario ||
      typeof diario !== "object" ||
      Array.isArray(diario) ||
      diario.calendarDate !== fecha
    )
      throw Error("Resumen inválido");
    const [fila] = await sql(guardarDia, [
      usuario,
      fecha,
      JSON.stringify([...actividades.values()]),
      JSON.stringify(diario),
    ]);
    if (fila?.cantidad !== actividades.size)
      throw Error("Sincronización incompleta");
    return {
      estado: "ok",
      resumen:
        fecha + " · Actividades: " + actividades.size + " y resumen diario.",
    };
  };
}
