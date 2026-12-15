import { test } from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { PGlite } from "@electric-sql/pglite";
import { sincronizador } from "./sync.mts";
import { api } from "./api.mts";

test("POST sync en PostgreSQL aislado, sin duplicados ni escrituras ante respuesta inválida", async (t) => {
  const db = new PGlite();
  t.after(() => db.close());
  await db.exec(
    await readFile(
      new URL("../migrations/20261215170000_garmin.sql", import.meta.url),
      "utf8",
    ),
  );
  await db.exec(
    "insert into garmin.users(username) values ('prueba'),('otro')",
  );
  let llamadas = 0,
    fallo = false,
    usuario = 1;
  const sync = sincronizador(1, async (ruta) => {
    llamadas++;
    const p = new URL(ruta, "https://ejemplo.invalid").searchParams;
    if (p.has("calendarDate"))
      return {
        calendarDate: fallo ? "1900-01-01" : p.get("calendarDate"),
        totalSteps: 123,
      };
    return [
      {
        activityId: 42,
        startTimeLocal: p.get("startDate") + " 10:00:00",
        distance: 5000,
        activityType: { typeKey: "running" },
      },
    ];
  });
  const origen = "https://ejemplo.invalid";
  const atender = api(
    async (q, v) => (await db.query<Record<string, unknown>>(q, v)).rows,
    async () => usuario,
    origen,
    sync,
  );
  const pedir = (body = "{}") =>
    atender(
      new Request(origen + "/api/v1/sync", {
        method: "POST",
        headers: { origin: origen, "x-notas": "1" },
        body,
      }),
    );
  assert.equal((await pedir('{"user_id":2}')).status, 422);
  usuario = 2;
  assert.equal((await pedir()).status, 503);
  assert.equal(llamadas, 0);
  usuario = 1;
  assert.equal((await pedir()).status, 200);
  await db.exec("update garmin.actividades set detalle='{}'");
  assert.equal((await pedir()).status, 200);
  fallo = true;
  assert.equal((await pedir()).status, 503);
  assert.deepEqual(
    (
      await db.query(
        "select id::int,tipo,distancia_m,detalle from garmin.actividades",
      )
    ).rows,
    [{ id: 42, tipo: "running", distancia_m: 5000, detalle: {} }],
  );
  assert.deepEqual(
    (await db.query("select datos->>'totalSteps' as pasos from garmin.diario"))
      .rows,
    [{ pasos: "123" }],
  );
});
