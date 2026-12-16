# Especificación: conector MCP de producción para Claude y Codex

**Carpeta**: `specs/0104-mcp-nube/`

**Creada**: 2026-12-16

**Estado**: cerrada

**Petición**: lo que pidió el usuario: "quiero crear un mcp que valga para codex y claude y utilice la base de datos de amplify .... lo quiero desplegado en produccion el mcp"

## Decisiones del propietario (2026-12-16)

| ID | Decisión |
|---|---|
| M1 | Solo lectura, con herramientas fijas: ni SQL libre ni escritura. |
| M2 | Acceso con un token personal (`Authorization: Bearer`), que pone el propietario como secreto de Amplify (`GARMIN_MCP_TOKEN`) y en una variable de entorno de su PC. Sin OAuth. |
| M3 | Autoriza que los datos de salud y entrenamiento que devuelva el MCP lleguen a los modelos de Anthropic (Claude) y de OpenAI (Codex) cuando él los use. Enmienda el principio II y `privacidad.md`. |

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Preguntar a Claude o a Codex por mis datos de la nube (Prioridad: P1)

Desde Claude Code o Codex, en cualquier ordenador donde tenga el token, el propietario pregunta «¿cómo voy esta semana?» y el agente lee los datos de la base de Amplify con las herramientas del MCP, sin abrir el panel ni encender el PC de casa.

**Por qué esta prioridad**: es lo que ha pedido.

**Prueba independiente**: con el MCP configurado, `tools/list` devuelve las herramientas y `tools/call` de `estado` y de `plan` devuelve datos de producción.

**Escenarios de aceptación**:

1. **Dado** el token correcto, **cuando** el agente llama a una herramienta, **entonces** recibe los mismos datos que enseña el panel.
2. **Dado** un token ausente o incorrecto, **cuando** se llama al MCP, **entonces** responde 401 sin datos ni pistas.
3. **Dado** que falta `GARMIN_MCP_TOKEN` en producción, **cuando** se llama al MCP, **entonces** responde 503 y no atiende a nadie.

### Casos límite

- Una petición desde un navegador (con cabecera `Origin`): se rechaza.
- Una herramienta que no existe o argumentos no válidos: error de JSON-RPC, sin llamar a la Lambda.
- Respuestas grandes (vistas de todas las pestañas): la herramienta `vistas` pide la pestaña; sin ella, devuelve solo la lista de pestañas.
- La Lambda o la base no responden: error de la herramienta con un mensaje fijo, sin detalles internos.

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: El MCP DEBE publicarse en `https://garmin-claude.amplify.app/mcp` con el transporte Streamable HTTP de MCP, sin estado y con respuestas JSON, para que valga en Claude Code y en Codex.
- **FR-002**: DEBE exigir `Authorization: Bearer <token>` y compararlo en tiempo constante con `GARMIN_MCP_TOKEN`. El token no se registra, no se guarda en git ni sale en respuestas.
- **FR-003**: DEBE ofrecer solo herramientas de lectura que pasan a la Lambda privada rutas GET ya existentes de `/api/v1/`: `estado`, `vistas` (por pestaña), `actividad`, `comparar`, `plan`, `peso`, `bascula`, `notas`, `comidas`, `seguimiento` y `recalculo`.
- **FR-004**: NO DEBE escribir en la base ni en Garmin, ni pasar a la Lambda las credenciales de Garmin ni la clave de OpenAI.
- **FR-005**: La Lambda sigue sin URL pública ni permisos nuevos; el MCP la invoca desde el servidor de Amplify como el puente del panel.
- **FR-006**: El README de `infra/` DEBE explicar cómo poner el secreto y configurar el MCP en Claude Code y en Codex.

### Datos implicados

- Lo que ya sirve la API del panel (actividades, plan, peso, báscula, notas, comidas, seguimiento), del usuario de la configuración (id 1). No hay tablas nuevas.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: Con el token, `initialize`, `tools/list` y `tools/call` de `estado` funcionan contra producción.
- **SC-002**: Sin token, con uno incorrecto o con `Origin`, la respuesta es 401 o 403 y la Lambda no se invoca.
- **SC-003**: Claude Code y Codex listan las herramientas del conector `garmin-nube`.

## Supuestos

- El token lo genera y lo guarda el propietario; ningún agente lo ve ni lo escribe.
- Sin límite de peticiones propio en esta spec (pendiente P1).

## Datos sensibles *(obligatorio)*

- Expone datos de salud en una dirección pública: la protección es el token (largo y aleatorio, ≥ 32 caracteres), HTTPS y solo lectura. Si se filtra, el propietario lo cambia en Amplify y deja de valer.
- Por la decisión M3, los datos que lea el agente van a Anthropic u OpenAI. Nada de esto va a git, registros ni respuestas de error.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Límite de peticiones por minuto en `/mcp`. | 0104 | baja | pendiente |
| P2 | OAuth para usarlo también desde claude.ai y el móvil. | 0104 | baja | pendiente |

## Registro de cambios de la spec

- 2026-12-16 — creada, con las decisiones M1, M2 y M3 del propietario.
- 2026-12-16 — aprobada por el propietario («Apruebo la spec»).
- 2026-12-16 — plan aprobado por el propietario («Apruebo el plan»); en curso.
- 2026-12-16 — cerrada: desplegada en producción y probada con Claude Code y Codex; P1 y P2 siguen pendientes.
