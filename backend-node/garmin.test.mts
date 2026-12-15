import { test } from "node:test";
import assert from "node:assert/strict";
import { clienteGarmin } from "./garmin.mts";

test("Garmin limita el destino y renueva tras 401 sin reenviar la clave a los recursos", async () => {
  let sesiones = 0,
    lecturas = 0;
  const leer = clienteGarmin(
    async (url, init) => {
      assert.equal(
        new URL(String(url)).hostname,
        "personal.connectapi.garmin.com",
      );
      assert.equal(init?.redirect, "error");
      const auth = new Headers(init?.headers).get("authorization");
      if (init?.method === "POST") {
        assert.equal(auth, "ApiKey ficticia");
        return Response.json({ access_token: "prueba" + ++sesiones });
      }
      assert.equal(auth, "Bearer prueba" + sesiones);
      return ++lecturas === 1
        ? new Response(null, { status: 401 })
        : Response.json([]);
    },
    () => "ficticia",
  );
  await assert.rejects(leer("//otro.invalid/"));
  assert.equal(sesiones, 0);
  await leer("/simulado");
  await leer("/simulado");
  assert.equal(sesiones, 2);
  assert.equal(lecturas, 3);
});

test("un fallo de red no filtra credenciales", async () => {
  const leer = clienteGarmin(
    async () => {
      throw Error("dato privado");
    },
    () => "ficticia",
  );
  await assert.rejects(leer("/simulado"), {
    message: "No se pudo contactar con Garmin.",
  });
});
test("acepta el token de texto plano de la API personal", async () => {
  const leer = clienteGarmin(async (_, opciones) => {
    if (opciones?.method === "POST") return new Response("eyJ.simulado.firma\n");
    const correcto = new Headers(opciones?.headers).get("authorization") === "Bearer eyJ.simulado.firma";
    return Response.json({ correcto });
  }, () => "ficticia");
  assert.deepEqual(await leer("/simulado"), { correcto: true });
});
