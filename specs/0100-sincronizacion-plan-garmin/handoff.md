# Transferencia de la spec 0100 a Claude Code

- **Spec**: 0100-sincronizacion-plan-garmin
- **Rama**: feature/0100-sincronizacion-plan-garmin
- **Copia oficial**: C:\Develop\garmin-claude
- **Agente emisor**: Codex
- **Agente receptor**: Claude Code
- **Estado**: implementación
- **Fase completada**: especificación, plan, tareas y análisis de coherencia.
- **Siguiente tarea autorizada**: implementar T001–T043, verificar cada tarea, completar registro y cierre. Sin push, PR, merge, etiqueta ni despliegue.
- **Commit base**: 24b5dc6
- **Comprobaciones**: análisis de coherencia ejecutado; transferencia pendiente de validación final; no se ha ejecutado código de producción.
- **Bloqueos**: no se permite leer datos reales, usar Garmin real, hacer push, PR, merge, etiqueta ni despliegue. La ingeniería inversa se regenera al cierre.
- **Aprobaciones**: spec y plan aprobados por el propietario; tareas autorizadas; sin autorización de integración.
- **Fecha**: 2026-12-13

## Aprobaciones y comprobaciones previas

- `spec.md` está en estado `aprobada`.
- `plan.md` está aprobado por el propietario.
- `tasks.md` contiene 43 tareas sin marcar hasta verificarlas.
- El registro de cambios de la spec recoge la aprobación de spec y plan.

Antes de tocar código, Claude Code DEBE ejecutar: `git status --short`, `git branch --show-current`, `git log --oneline origin/main..`, comprobar `core.hooksPath` (`.githooks`) y la existencia de `pre-commit`, `commit-msg` y `pre-push`. Debe leer `spec.md`, `plan.md`, `tasks.md`, `data-model.md`, `contracts/plan-garmin.md`, `quickstart.md` y este handoff, y ejecutar `comprobar.py transferencia specs/0100-sincronizacion-plan-garmin/handoff.md`. Si hay discrepancias, cambios ajenos, rama incorrecta o falta una aprobación, debe detenerse.

## Alcance funcional aprobado

Hay dos acciones separadas:

1. **Descargar plan desde Garmin**: lee un intervalo, guarda una copia local idempotente y la presenta en PLAN. No escribe en Garmin.
2. **Sincronizar plan**: compara, muestra diferencias, permite seleccionar operaciones, exige confirmación y aplica solo las seleccionadas.

### Reglas inmutables

- Descargar y comparar no escriben en Garmin.
- Toda escritura externa requiere confirmación explícita.
- Solo se permiten crear, actualizar o marcar como cancelada; nunca borrar físicamente de forma automática.
- Una desaparición en un lado se muestra como diferencia y requiere decisión.
- Con identidad Garmin, esa identidad reconoce la sesión. Sin identidad, solo se propone equivalencia con fecha y contenido estructurado inequívocos.
- Un posible duplicado o conflicto no se aplica automáticamente.
- Las opciones son conservar PLAN, conservar Garmin, conservar ambas o cancelar.
- La sincronización trabaja por diferencias seleccionadas, no por todo el intervalo por defecto.
- Un resultado incierto no se reenvía automáticamente; exige consulta o resolución manual.
- El plan base de la media maratón permanece intacto. Vincular una sesión adicional a la previsión base requiere acción explícita.
- No se sincronizan actividades, objetivos, nutrición, peso ni notas.

## Documentos normativos

- `spec.md`: FR-001–FR-020, SC-001–SC-011, historias y privacidad.
- `plan.md`: contexto técnico, puertas y estructura.
- `research.md`: decisiones de separación, equivalencias, incertidumbre y retención.
- `data-model.md`: entidades, campos, estados y transiciones.
- `contracts/plan-garmin.md`: operaciones de lectura, comparación, aplicación y resolución.
- `quickstart.md`: validación sintética.
- `tasks.md`: T001–T043.

En caso de contradicción, manda la constitución; después la spec aprobada; después plan/modelo; finalmente tareas. Un requisito nuevo debe volver a la spec.

## Orden de implementación

### Preparación y base

- T001–T004: fixtures, tipos, contratos y claves.
- T005–T009: migración, repositorios, huellas, transiciones, aislamiento e idempotencia.
- No activar escrituras externas antes de verificar estados y recuperación.

### US1: descarga de solo lectura

- T010–T016: lector Garmin aislado, descarga idempotente, frescura, PLAN y pruebas.
- Verificar repetición sin duplicados y cero escrituras en el doble Garmin.

### US2: comparación

- T017–T022: clasificación, conflictos, posibles duplicados, pantalla y pruebas.
- Verificar una sola clasificación por diferencia y plan base intacto.

### US3: sincronización confirmada

- T023–T032: resumen, aplicación por diferencia, transiciones, doble de escritura, diálogo, progreso, invalidación y pruebas.
- T032 debe probar confirmación parcial, no escritura previa, idempotencia, concurrencia, cancelación lógica, incertidumbre y acceso a pendientes/conflictos/inciertos en menos de tres acciones, en escritorio y 375 px.

### US4 y cierre

- T033–T036: historial, reintento seguro, interfaz y pruebas.
- T037–T043: comprobaciones, navegador, documentación, criterios, historial, pendientes, handoff final y cierre.

## Privacidad y seguridad

- Usar datos sintéticos, PostgreSQL desechable y Garmin simulado.
- No leer `.env`, `.garmin_tokens`, `data/`, base real ni Garmin real.
- No incluir datos personales, credenciales, cadenas de conexión o respuestas completas en código, fixtures, logs, commits o documentación.
- Filtrar sesiones, diferencias, operaciones, cachés e historiales por el usuario actual.
- No aceptar el usuario desde el cuerpo de una petición ni registrar payloads sensibles.

## Git y commits

- Commits pequeños al terminar cada fase o conjunto de tareas verificadas.
- Añadir ficheros uno a uno; nunca `git add .`.
- Mensajes `tipo(0100): descripción` en español.
- Marcar `[X]` solo después de comprobar la tarea.
- No usar `--no-verify`, reset, clean, rebase, push o merge.

## Verificación obligatoria

Ejecutar y registrar resultado, pendiente o motivo de no ejecución para migración y PostgreSQL desechable; backend con dobles; `comprobar.py coherencia`, `contrato`, `topologia`, `specs`, `docs` y `ci`; tipos, lint, Vitest, compilación, Playwright, accesibilidad; revisión en escritorio y 375 px, ambos temas, teclado y consola limpia; y todos los escenarios de `quickstart.md`. Comprobar expresamente que descargar, comparar y abrir PLAN no escriben en Garmin. Lo no ejecutado queda pendiente.

## Cierre esperado

Todas las tareas T001–T043 deben estar `[X]` con evidencia. Actualizar `ARQUITECTURA.md`, `CHANGELOG.md`, `docs/criterios.md`, `docs/fuente/historial.json` y `specs/README.md` cuando aplique; ejecutar `docs/generar.py`, `comprobar.py specs` y `comprobar.py docs`; actualizar este handoff con el commit final y `Agente receptor: Codex`; y pasar `spec.md` a `cerrada` solo al completar el cierre.

## Límites de autoridad

Claude Code puede implementar, corregir dentro del alcance aprobado, probar y documentar. No puede cambiar requisitos, leer datos reales, sincronizar Garmin real, hacer push, abrir PR, mezclar, etiquetar ni desplegar. Los defectos fuera de alcance se registran como pendientes y se detiene la parte afectada si cambia el comportamiento aprobado.
