# Especificación: Flujo de handoff verificable entre agentes

**Carpeta**: `specs/0084-flujo-handoff/`

**Creada**: 2026-12-07

**Estado**: cerrada

**Petición**: mejorar y optimizar el flujo de trabajo cuando Codex y Claude colaboran sobre una misma rama.

## Escenarios de uso y pruebas

### Historia 1 - Entrega estructurada entre agentes (Prioridad: P1)

Como propietario del proyecto, quiero que la entrega de una fase entre Codex y Claude quede descrita en un artefacto versionado y verificable.

**Por qué esta prioridad**: evita depender del historial de conversación y reduce errores de rama, copia o tarea autorizada.

**Prueba independiente**: crear una entrega ficticia, validarla con el comprobador y reanudarla desde una sesión nueva.

**Escenarios de aceptación**:

1. **Dado** un cambio con spec, plan y tareas aprobados, **cuando** Codex termina una fase, **entonces** deja un handoff con rama, commit, fase completada y siguiente tarea autorizada.
2. **Dado** un handoff versionado, **cuando** Claude lo recibe, **entonces** puede identificar el siguiente trabajo sin leer la conversación anterior.

### Historia 2 - Validación previa segura (Prioridad: P1)

Como agente receptor, quiero validar automáticamente el contexto antes de editar para no trabajar en la rama, copia o estado equivocados.

**Por qué esta prioridad**: protege el trabajo existente y evita mezclar pruebas aisladas con cambios reales.

**Prueba independiente**: ejecutar la validación con rama incorrecta, cambios pendientes, hooks ausentes y otro worktree activo.

**Escenarios de aceptación**:

1. **Dado** un contexto inválido, **cuando** se ejecuta la validación, **entonces** falla con una causa concreta y no permite comenzar la fase.
2. **Dado** un contexto válido, **cuando** se ejecuta la validación, **entonces** confirma rama, copia, hooks, aprobaciones y tarea siguiente.

### Historia 3 - Estados y trazabilidad (Prioridad: P2)

Como propietario, quiero conocer la fase exacta de cada cambio y sus comprobaciones para poder reanudarlo sin ambigüedad.

**Por qué esta prioridad**: hace visible el progreso y permite distinguir trabajo pendiente de trabajo verificado.

**Prueba independiente**: avanzar una spec ficticia por los estados y comprobar que cada transición queda en un commit.

**Escenarios de aceptación**:

1. **Dado** un cambio en una fase, **cuando** se completa la comprobación requerida, **entonces** el estado y la evidencia quedan registrados.
2. **Dado** un estado sin la evidencia exigida, **cuando** se intenta avanzar, **entonces** la validación lo rechaza.

### Casos límite

- La rama indicada no coincide con la rama activa.
- Hay cambios sin confirmar ajenos a la tarea.
- Falta una aprobación o el handoff apunta a una tarea ya completada.
- Dos worktrees usan la misma rama.
- La copia de prueba no está documentada o contiene artefactos de otra spec.
- Los hooks Git no están activos o apuntan a una ruta inexistente.

## Requisitos

### Requisitos funcionales

- **FR-001**: El proceso DEBE disponer de un handoff versionado con spec, rama, agente, fase, commit, siguiente tarea, aprobaciones, comprobaciones y bloqueos.
- **FR-002**: El proceso DEBE validar rama, estado Git, copia de trabajo, hooks y aprobaciones antes de permitir una nueva fase.
- **FR-003**: El proceso DEBE rechazar una transferencia con cambios ajenos, rama incorrecta, trabajo concurrente o tarea no autorizada.
- **FR-004**: El proceso DEBE registrar estados de fase y exigir evidencia antes de avanzar.
- **FR-005**: Las pruebas ficticias DEBEN quedar separadas y localizables, sin mezclarse con la rama de trabajo real.
- **FR-006**: La validación DEBE poder ejecutarse en Windows con las herramientas existentes del proyecto.
- **FR-007**: El proceso NO DEBE publicar, integrar ni desplegar sin la autorización expresa del propietario.
- **FR-008**: La mejora NO DEBE modificar la lógica deportiva, los datos de Garmin/Supabase ni las aplicaciones actuales.

## Criterios de éxito

### Resultados medibles

- **SC-001**: Una sesión nueva identifica el siguiente trabajo únicamente con el handoff y los artefactos versionados.
- **SC-002**: El comprobador rechaza el 100 % de los escenarios negativos definidos para rama, cambios, hooks, aprobaciones y concurrencia.
- **SC-003**: Un contexto válido se valida con un único comando reproducible en Windows.
- **SC-004**: Cada transición de fase queda asociada a un commit y a una lista de comprobaciones.
- **SC-005**: Las pruebas aisladas no modifican la rama de trabajo real ni `main`.
- **SC-006**: Las comprobaciones existentes (`comprobar.py specs`, `docs` y `git`) continúan en OK.

## Supuestos

- Se mantiene el reparto Codex-analista y Claude-implementador de la spec 0082.
- Se mantiene un solo agente escribiendo en una copia de trabajo a la vez.
- La primera versión será manual y verificable; no incluirá orquestador ni MCP.

## Datos sensibles

- No se manejan datos personales, deportivos, credenciales, Garmin ni Supabase.
- Los handoffs y pruebas usarán únicamente metadatos de Git y ejemplos ficticios.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Orquestación automática entre agentes | Diseño inicial | baja | pendiente |
| P2 | Servidor MCP compartido | Diseño inicial | baja | pendiente |
| P3 | Observabilidad de costes y ejecuciones | Diseño inicial | baja | pendiente |
| P4 | Probar la transferencia con una sesión nueva sin contexto y con Codex como receptor real (SC-001) | T011 | media | pendiente |
| P5 | Las copias de trabajo de Claude Code nacen con `core.hooksPath` absoluto (hacia los hooks de la carpeta principal) en `config.worktree`; `transferencia` y `git` exigen `.githooks` | Traslado de la rama | baja | pendiente |

## Registro de cambios de la spec

- 2026-12-07 — creada como borrador a partir de la revisión del flujo de la spec 0082.
- 2026-12-07 — el propietario aprueba la spec y autoriza preparar el plan.
- 2026-12-07 — el propietario aprueba el plan y autoriza generar las tareas.
- 2026-12-07 — Claude Code recibe el handoff de Codex (ded7a6e, transferencia en OK). Al contrastar T001–T010, T006 no validaba el estado ni las aprobaciones de la spec: corregida en `comprobar.py` (1964378). Con autorización del propietario, la rama pasa de la carpeta principal a la copia de trabajo de Claude Code y `handoff.md` cambia su copia oficial.
- 2026-12-07 — T011–T014 verificadas con `pruebas_transferencia.py` (26 escenarios en OK) y T015–T016 con `comprobar.py coherencia`, `reglas`, `docs`, `specs` y `git` en OK. SC-001 se cumple en parte (0084/P4) y SC-002 se cumple tras corregir T006.
- 2026-12-07 — cerrada.
