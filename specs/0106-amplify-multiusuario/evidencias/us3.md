# US3 · Privilegios y secretos del propietario (T036–T040)

2026-12-17 · Claude Code · Linux, Python 3.14, Node 22. Dobles que fallan si se les llama: ni Garmin, ni OpenAI, ni AWS.

## Tres barreras

1. **BFF** (`app/_lib/autorizacion.mjs`, `route.js`): lista positiva por rol antes de invocar la Lambda; las
   credenciales de Garmin y la clave de OpenAI solo se añaden con la cuenta propietaria y en sus rutas.
2. **Lambda** (`lambda_handler.atender`, `security.autorizar`): la misma lista, identidad del contrato v2 comprobada en
   la base, y 400 si llegan secretos con una cuenta ordinaria o desde el MCP.
3. **Servicios** (`domain/identidad.exigir_propietario`): sincronizar en la nube, publicar, reprogramar y pendientes,
   interpretar con OpenAI, abrir la sesión de Garmin (nube y PC) y aplicar el recálculo lanzan `SoloPropietario`
   (403) con una petición de cuenta ordinaria, antes de cualquier llamada. Sin petición (el PC) no cambian.

| Prueba | Resultado |
|---|---|
| `backend/tests/contract/test_privilegios_0106.py` | 3 OK: cuenta ordinaria parada en las 8 integraciones antes de llamar; propietario y PC no bloqueados; matriz de solo propietario y lectura MCP |
| `backend/tests/unit/test_lambda.py` (`ContratoV2Test`) | OK: lista por rol, MCP solo lectura del propietario, secretos con cuenta ordinaria → 400 sin llamar |
| `node --test app/_lib/*.test.mjs` | 26 OK (autorización y evento v2 del MCP) |
| `npx vitest run` | 127 OK (+1 fallo previo, ver us2.md): Entrenamientos no disponible para cuenta ordinaria; sin «Recalcular» ni «Sincronizar» |

## MCP (T039)

`app/mcp/route.js` fija la identidad de la única cuenta propietaria activa con `garmin.propietario_mcp()` (rol
`garmin_puente`); si no hay exactamente una, no lee nada. Mantiene el token personal y la lista de herramientas GET;
la Lambda vuelve a comprobar `origen: mcp` (solo GET de la lista y solo el propietario). La reserva de cuota común es
de US4 (T044).

## T038 · `POST /api/v1/recalculo` en la nube: decisión pendiente del propietario

`recalculo_service.aplicar()` cambia días y semanas del plan y crea, programa y **borra** entrenamientos en Garmin
con `garmin_client.conectar()`, que usa `.garmin_tokens` del PC. En la nube la ruta estaba permitida a la cuenta
propietaria (no está en `RUTAS_SOLO_PC`): sin esos tokens, `conectar()` falla antes de tocar el plan, salvo que no
haya cambios (entonces solo devuelve el resumen). La constitución dice que el plan en Garmin se escribe solo desde el
PC. **No he cambiado el comportamiento del propietario**: sigue permitida para él en la nube y ahora está denegada a
cualquier otra cuenta (lista positiva y `exigir_propietario`). Pregunta abierta al propietario: ¿se añade
`/api/v1/recalculo` (POST) a `RUTAS_SOLO_PC` para que en la nube responda «Solo desde el PC»?
