# Plan de implementación: Flujo de handoff verificable entre agentes

**Carpeta**: `specs/0084-flujo-handoff/` | **Spec**: [spec.md](spec.md)

**Estado del plan**: aprobado por el propietario el 2026-12-07.

## Resumen

Formalizar el intercambio de trabajo entre Codex y Claude mediante un handoff versionado, un validador reproducible y estados de fase explícitos. La primera versión será local y manual: no habrá orquestador, MCP ni publicación automática.

## Contexto técnico

- **Plataforma**: Windows 11 y PowerShell.
- **Artefactos**: Markdown versionado en Git.
- **Herramientas existentes**: `comprobar.py`, hooks de `.githooks/`, Spec Kit y scripts PowerShell del proyecto.
- **Ámbito**: proceso de desarrollo y documentación; no se modifica la aplicación ni los datos.
- **Nueva capacidad prevista**: comprobación reproducible de transferencia, probablemente como subcomando de `comprobar.py` y una plantilla de `handoff.md`.

## Diseño propuesto

### Handoff versionado

Cada spec activa tendrá `handoff.md` con campos obligatorios: spec, rama, copia oficial, agente emisor, agente receptor, estado, fase completada, siguiente tarea autorizada, commit base, aprobaciones, comprobaciones, bloqueos y fecha.

### Validador de transferencia

Un comando local validará el handoff contra el repositorio actual: rama, estado limpio, `core.hooksPath`, hooks requeridos, existencia de aprobaciones, primer task pendiente, commit indicado y worktrees que usen la rama. Devolverá salida no cero y una causa concreta ante cualquier discrepancia.

### Estados

Se usarán estados documentales: `análisis`, `plan aprobado`, `tareas preparadas`, `implementación`, `verificación`, `cierre` y `bloqueada`. No se permitirá avanzar solo cambiando texto: cada transición exigirá evidencia y commit.

### Pruebas aisladas

Las pruebas ficticias tendrán una ubicación explícita y un identificador de rama separado. El handoff indicará si la copia es de prueba o de trabajo real. No se publicarán automáticamente.

## Comprobación de la constitución

| Principio | Evaluación |
|---|---|
| I. La media maratón manda | Cumple: no toca entrenamiento ni aplicación deportiva. |
| II. Privacidad | Cumple: solo usa metadatos de Git y ejemplos ficticios. |
| III. Decide el usuario | Cumple: mantiene aprobaciones y autorización de integración. |
| IV. En español | Cumple: documentación y mensajes en español. |
| V–VI. Fuente única e interfaz | Cumple: no altera datos ni interfaz. |
| VII. Verificado y documentado | Cumple: añade pruebas reproducibles y documentación. |
| VIII. Git | Cumple: conserva ramas, hooks, commits pequeños y no publica sin permiso. |
| IX. Colaboración | Cumple: hace explícita la transferencia entre agentes. |

## Fases

1. **Investigación y contrato**: revisar `comprobar.py`, hooks y formatos existentes; definir esquema de `handoff.md` y estados.
2. **Validador**: implementar el subcomando y mensajes de error sin modificar comandos existentes.
3. **Integración documental**: plantilla, reglas compartidas, `quickstart.md` y documentación arquitectónica.
4. **Pruebas**: escenarios válidos y negativos en copias aisladas, incluyendo rama, cambios ajenos, hooks, aprobaciones y concurrencia.
5. **Cierre**: comprobaciones del proyecto, criterios de éxito, documentación y commit final.

## Riesgos y mitigaciones

| Riesgo | Mitigación |
|---|---|
| El validador da falsa sensación de aislamiento | Documentar que es una barrera de proceso; mantener hooks y revisión humana. |
| Worktree eliminado o inaccesible | Validar existencia y ruta antes de transferir. |
| Handoff desactualizado | Exigir commit base y estado limpio. |
| Duplicación de reglas | Hacer que `AGENTS.md` sea contrato y que el validador cite reglas existentes. |

## Verificación

- Validar el comando en una copia limpia y en escenarios negativos reproducibles.
- Ejecutar `comprobar.py specs`, `docs`, `git` y las comprobaciones aplicables.
- Confirmar que no cambian archivos deportivos, datos personales ni `main`.

## Puerta de salida

El plan queda listo para aprobación del propietario. Tras aprobarlo se generarán `tasks.md`, `research.md`, `quickstart.md` y el análisis de coherencia.
