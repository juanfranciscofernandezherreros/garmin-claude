# Plan técnico: conector MCP de producción

**Spec**: [spec.md](spec.md) · **Rama**: `feature/0104-mcp-nube` · **Estado del plan**: aprobado (2026-12-16)

## Resumen

Una ruta nueva de la web de Amplify, `app/mcp/route.js`, habla MCP (Streamable HTTP, sin estado, respuestas JSON) y
traduce cada herramienta a una petición GET de `/api/v1/` que pasa a la Lambda privada, igual que el puente del
panel. La lógica del protocolo vive en un módulo sin dependencias que se prueba con `node --test`.

## Contexto técnico

- Next.js 16 en Amplify Gen3 (Node 24), `@aws-sdk/client-lambda` ya instalado. Sin dependencias nuevas: el SDK de MCP
  no hace falta para un servidor sin estado con 4 métodos.
- Versiones de protocolo admitidas: `2025-06-18`, `2025-03-26` y `2024-11-05` (se negocia la que pida el cliente o la
  más nueva). Métodos: `initialize`, `ping`, `tools/list`, `tools/call`; las notificaciones responden 202 sin cuerpo.
  `GET` y `DELETE` responden 405 (no hay flujo SSE ni sesiones).
- Comprobaciones por orden, antes de leer el cuerpo: `GARMIN_MCP_TOKEN` presente y de ≥ 32 caracteres (si no, 503);
  sin cabecera `Origin` (si no, 403); `Authorization: Bearer` igual al secreto, comparando los SHA-256 con
  `timingSafeEqual` (si no, 401 con `WWW-Authenticate: Bearer`). Cuerpo ≤ 64 KB.
- Herramientas → rutas GET (cabecera `x-notas: 1`; sin credenciales de Garmin ni clave de OpenAI):

  | Herramienta | Argumentos | Ruta |
  |---|---|---|
  | `estado` | — | `/api/v1/estado` |
  | `vistas` | `pestana` (opcional) | `/api/v1/vistas`; sin pestaña, solo la lista de pestañas y la fecha |
  | `actividad` | `id` | `/api/v1/vistas/actividad/{id}` |
  | `comparar` | `a`, `b` | `/api/v1/comparacion?a=&b=` |
  | `plan`, `peso`, `bascula`, `notas`, `comidas`, `seguimiento`, `recalculo` | — | `/api/v1/<nombre>` |

- Salida: el JSON de la API como texto. Errores de la API (4xx) y fallos de la Lambda, con `isError: true` y un
  mensaje fijo; nunca detalles internos. Más de 500 000 caracteres: error que pide filtrar (por pestaña).
- La invocación de la Lambda se saca a `app/_lib/panel.mjs`, que usan el puente y el MCP (mismo código, sin cambios
  de comportamiento del puente).

## Comprobación de la constitución

- **II (privacidad)**: cambia: datos de salud en una dirección pública con token y hacia los modelos de Anthropic y
  OpenAI (decisiones M2 y M3). Se enmienda la constitución (9.0.0 → 10.0.0, mayor) y `privacidad.md` en este cambio.
- **III**: solo lectura (M1); no cambia nada del plan ni de Garmin.
- **VII y VIII**: pruebas del módulo, documentación y commits fichero a fichero.

## Estructura

- `app/_lib/mcp.mjs` (nuevo): protocolo y herramientas; recibe la función que invoca la API.
- `app/_lib/mcp.test.mjs` (nuevo): pruebas con `node --test`.
- `app/_lib/panel.mjs` (nuevo): invocar la Lambda y devolver `{status, headers, body}`.
- `app/mcp/route.js` (nuevo): autenticación, límites y respuesta HTTP.
- `app/api/v1/[...path]/route.js`: usa `panel.mjs`.
- `infra/README.md`: secreto `GARMIN_MCP_TOKEN` y configuración en Claude Code y Codex.
- Constitución, `privacidad.md`, `CLAUDE.md`, `ARQUITECTURA.md` y `CHANGELOG.md`.

## Despliegue

Solo la web (`aws amplifygen3 deploy`); la Lambda no cambia. El propietario pone `GARMIN_MCP_TOKEN` como secreto en
Amplify y la misma cadena en la variable de entorno de su PC; luego se prueba con `curl` y en los dos clientes.

## Seguimiento de la complejidad

Sin desviaciones.
