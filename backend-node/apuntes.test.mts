import { test } from "node:test";
import assert from "node:assert/strict";
import { DatabaseSync } from "node:sqlite";
import { apuntes } from "./apuntes.mts";

for (const tipo of ["notas", "comidas"] as const) {
  test(tipo + " con dos usuarios aislados", async (t) => {
    const db = new DatabaseSync(":memory:");
    t.after(() => db.close());
    db.exec("ATTACH ':memory:' AS garmin");
    db.exec(
      `CREATE TABLE garmin.${tipo}(id INTEGER PRIMARY KEY,user_id INTEGER,fecha TEXT,momento INTEGER,texto TEXT,modificada TEXT)`,
    );
    const consulta = async (sql: string, valores: (number | string)[]) =>
      db
        .prepare(sql)
        .all(Object.fromEntries(valores.map((v, i) => ["$" + (i + 1), v])));
    const fecha = "2026-12-15";
    const a = apuntes(consulta, 1, tipo, fecha);
    const b = apuntes(consulta, 2, tipo, fecha);
    const cambio =
      tipo === "notas" ? { texto: "prueba" } : { texto: "prueba", momento: 3 };
    const entrada = { ...cambio, fecha };
    await assert.rejects(a.crear({ ...entrada, user_id: 2 }), { estado: 422 });
    await assert.rejects(a.crear({ ...entrada, fecha: "2026-02-29" }), {
      estado: 400,
    });
    await assert.rejects(a.crear({ ...entrada, texto: " " }), { estado: 400 });
    if (tipo === "comidas") {
      await assert.rejects(a.crear({ ...entrada, fecha: "2026-12-16" }), {
        estado: 400,
      });
      await assert.rejects(a.crear({ ...entrada, momento: 7 }), {
        estado: 400,
      });
    }
    const fila = await a.crear({ ...entrada, texto: " prueba " });
    assert.deepEqual({ ...fila }, { ...entrada, id: 1 });
    assert.equal((await b.listar()).items.length, 0);
    await assert.rejects(b.cambiar(1, cambio), { estado: 404 });
    await assert.rejects(b.borrar(1), { estado: 404 });
    assert.equal(
      (await a.cambiar(1, { ...cambio, texto: "nuevo" })).texto,
      "nuevo",
    );
    assert.equal((await a.borrar(1)).id, 1);
    assert.equal((await a.listar()).items.length, 0);
  });
}
