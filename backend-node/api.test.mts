import { test } from "node:test";
import assert from "node:assert/strict";
import { DatabaseSync } from "node:sqlite";
import { api } from "./api.mts";

test("API privada y pesajes separados por origen", async (t) => {
  const db = new DatabaseSync(":memory:");
  t.after(() => db.close());
  db.exec(`ATTACH ':memory:' AS garmin;
 CREATE TABLE garmin.pesos(user_id INTEGER,fecha TEXT,origen TEXT,kg REAL,actualizado TEXT,PRIMARY KEY(user_id,fecha,origen));
 INSERT INTO garmin.pesos VALUES(1,'2020-01-01','garmin',71,NULL);
 CREATE TABLE garmin.notas(id INTEGER PRIMARY KEY,user_id INTEGER,fecha TEXT,texto TEXT,modificada TEXT);
 CREATE TABLE garmin.comidas(id INTEGER PRIMARY KEY,user_id INTEGER,fecha TEXT,momento INTEGER,texto TEXT,modificada TEXT);`);
  const origen = "https://test.invalid";
  let usuario: number | null = null;
  const atender = api(
    async (sql, params) =>
      db
        .prepare(sql)
        .all(Object.fromEntries(params.map((v, i) => ["$" + (i + 1), v]))),
    async () => usuario,
    origen,
  );
  const pedir = (
    ruta: string,
    method = "GET",
    datos?: unknown,
    origin = origen,
  ) =>
    atender(
      new Request(origen + "/api/v1/" + ruta, {
        method,
        headers: { origin, "X-Notas": "1" },
        body: JSON.stringify(datos),
      }),
    );
  assert.equal((await pedir("health")).status, 200);
  assert.equal((await pedir("peso")).status, 403);
  usuario = 1;
  const ruta = "peso/2020-01-01";
  assert.equal(
    (await pedir(ruta, "PUT", { kg: 70 }, "https://otro.invalid")).status,
    403,
  );
  assert.equal((await pedir(ruta, "PUT", { kg: 27 })).status, 400);
  assert.equal((await pedir(ruta, "PUT", { kg: 70, user_id: 2 })).status, 422);
  assert.equal(
    (await pedir("notas", "POST", { texto: "x".repeat(21000) })).status,
    400,
  );
  for (const tipo of ["notas", "comidas"]) {
    const datos =
      tipo === "notas" ? { texto: "abc" } : { texto: "abc", momento: 2 };
    assert.equal(
      (await pedir(tipo, "POST", { ...datos, fecha: "2020-01-01" })).status,
      200,
    );
    assert.equal((await pedir(tipo + "/1", "PATCH", datos)).status, 200);
    usuario = 2;
    assert.deepEqual(await (await pedir(tipo)).json(), { items: [] });
    assert.equal((await pedir(tipo + "/1", "DELETE")).status, 404);
    usuario = 1;
    assert.equal((await pedir(tipo + "/1", "DELETE")).status, 200);
  }
  for (const kg of [62, 64])
    assert.equal((await pedir(ruta, "PUT", { kg })).status, 200);
  assert.equal((await pedir(ruta, "DELETE")).status, 200);
  assert.deepEqual(await (await pedir("peso")).json(), {
    items: [{ fecha: "2020-01-01", kg: 71, origen: "garmin" }],
  });

  // Equivalencia con FastAPI (spec 0103, T002)
  const mala = await pedir("peso/2020-02-30", "PUT", { kg: "70" });
  assert.equal(mala.status, 422, "el cuerpo se valida antes que la fecha");
  assert.deepEqual(await mala.json(), {
    code: "validacion",
    message: "Datos no válidos.",
    request_id: null,
    field_errors: null,
  });
  assert.equal((await pedir("peso/2020-02-30", "PUT", { kg: 70 })).status, 400);
  assert.deepEqual(await (await pedir(ruta, "PUT", { kg: 72.25 })).json(), {
    fecha: "2020-01-01",
    origen: "manual",
    kg: 72.2,
  });
  assert.equal(
    (await pedir("notas/1000000000000000", "PATCH", { texto: " " })).status,
    422,
    "id fuera de rango antes que la regla del texto",
  );
});
