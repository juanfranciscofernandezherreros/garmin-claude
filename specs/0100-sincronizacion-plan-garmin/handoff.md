# Transferencia de la spec 0100 a Claude Code

- **Spec**: 0100-sincronizacion-plan-garmin
- **Rama**: feature/0100-sincronizacion-plan-garmin
- **Copia oficial**: C:\Develop\garmin-claude
- **Agente emisor**: Codex
- **Agente receptor**: Claude Code
- **Estado**: implementación
- **Fase completada**: especificación, plan, tareas y análisis de coherencia.
- **Siguiente tarea autorizada**: implementar T001–T043, verificar cada tarea, completar registro y cierre. Sin push, PR, merge, etiqueta ni despliegue.
- **Commit base**: d4961ae
- **Comprobaciones**: análisis de coherencia ejecutado; transferencia pendiente de validación final; no se ha ejecutado código de producción.
- **Bloqueos**: no se permite leer datos reales, usar Garmin real, hacer push, PR, merge, etiqueta ni despliegue. La ingeniería inversa se regenera al cierre.
- **Aprobaciones**: spec y plan aprobados por el propietario; tareas autorizadas; sin autorización de integración.
- **Fecha**: 2026-12-13

## Instrucción expresa del propietario: solo implementación

Hasta nueva orden explícita del propietario, Claude Code **NO DEBE ejecutar ninguna verificación**. Esto incluye tests unitarios o de integración, pruebas con PostgreSQL, pruebas frontend, Vitest, Playwright, accesibilidad, lint, tipos, compilación, builds, navegador, `comprobar.py`, validadores, CI, `comprobar.py transferencia` y cualquier prueba manual.

Durante este periodo:

- solo puede implementar las tareas aprobadas y corregir errores evidentes de implementación dentro del alcance;
- debe dejar todas las tareas en `[ ]`, aunque el código esté escrito;
- no puede declarar criterios superados, cerrar la spec ni completar la fase de registro y cierre;
- debe documentar que la verificación queda pendiente;
- no puede usar Garmin real, la base real, `.env`, `.garmin_tokens` ni `data/`;
- no puede hacer push, PR, merge, etiqueta o despliegue.

La fase de pruebas y comprobaciones se reanudará únicamente cuando el propietario lo solicite expresamente.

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

## Verificación pendiente, no ejecutar todavía

Quedan pendientes, y no deben ejecutarse todavía: migración y PostgreSQL desechable; backend con dobles; `comprobar.py coherencia`, `contrato`, `topologia`, `specs`, `docs` y `ci`; tipos, lint, Vitest, compilación, Playwright, accesibilidad; revisión en escritorio y 375 px, ambos temas, teclado y consola limpia; y todos los escenarios de `quickstart.md`.

## Cierre esperado

Cuando el propietario autorice la verificación, todas las tareas T001–T043 deberán estar `[X]` con evidencia. Solo entonces se actualizarán `ARQUITECTURA.md`, `CHANGELOG.md`, `docs/criterios.md`, `docs/fuente/historial.json` y `specs/README.md` cuando aplique; se ejecutarán `docs/generar.py`, `comprobar.py specs` y `comprobar.py docs`; se actualizará este handoff con el commit final y `Agente receptor: Codex`; y `spec.md` pasará a `cerrada`.

## Límites de autoridad

Claude Code puede implementar, corregir dentro del alcance aprobado, probar y documentar. No puede cambiar requisitos, leer datos reales, sincronizar Garmin real, hacer push, abrir PR, mezclar, etiquetar ni desplegar. Los defectos fuera de alcance se registran como pendientes y se detiene la parte afectada si cambia el comportamiento aprobado.

## Estado tras la implementación (Claude Code, 2026-12-13)

- **Código escrito** para T001–T036 y documentación de T040–T041. Todas las tareas siguen en `[ ]`.
- **Sin verificar nada**: no se ha ejecutado ningún test, lint, tipos, compilación, PostgreSQL desechable, navegador, `comprobar.py` ni `comprobar.py transferencia`. Ningún criterio se da por superado y la spec no se cierra.
- **Rama**: `feature/0100-sincronizacion-plan-garmin-implementacion`, salida de `2b00e64`, porque la rama de la spec está ocupada en la carpeta principal.
- **Pendiente**: T037–T039, T042 y T043; regenerar `docs/openapi-v1.json` (`comprobar.py contrato actualizar`) y `schema.d.ts`; revisar `docs/criterios.md`, `historial.json` y la ingeniería inversa al cierre.
- **Interpretaciones para revisar**: Garmin no tiene estado «cancelada», así que se renombra con «Cancelada · »; la comparación solo mira las sesiones estructuradas (`plan_sesiones`), no la previsión base, y no hay acción para vincularlas a ella; un entrenamiento programado en varias fechas no se actualiza ni se cancela; recrear una sesión desaparecida sube una plantilla nueva.
- **Antes de usarlo**: aplicar `backend/db/migrations/0100_plan_garmin.sql` tras una copia verificada.

## Verificación parcial y parada (2026-12-13)

El propietario autorizó verificar y después mandó saltarse las pruebas. Lo anterior sobre «sin verificar nada» queda sustituido por esto:

- **En OK**: tipos, lint, formato (ficheros tocados), Vitest (118), compilación, `comprobar.py contrato` y regeneración de `schema.d.ts`.
- **Backend**: 490 pruebas con 15 fallos. Corregidos los de contrato y los de datos de prueba (una sesión local sin `garmin_id` y la migración 0100 tras recrear la tabla); repetidos esos módulos, solo quedaban cinco de `tests.performance.auditoria.test_web`, que se ejecutaron sin `frontend/dist` y no se repitieron después de compilar.
- **Playwright**: 30 bien y 28 mal por las rutas `plan-garmin` sin respuesta en `tests/e2e/servidor.cjs`; añadidas, sin repetir. El puerto 5290 está reservado por Windows: usar `GARMIN_E2E_PUERTO`.
- **Sin hacer**: `comprobar.py coherencia`, `specs`, `docs` y `ci`, revisión en navegador y accesibilidad manual.
- Las tareas siguen en `[ ]` y la spec no se cierra.

**Actualización (2026-12-14)**: repetidas, pasan Playwright (58 de 58) y `test_web` (6, una omitida). `comprobar.py ci` se interrumpió y el propietario mandó saltarse todas las pruebas restantes: `comprobar.py` (salvo `contrato`) y la revisión en navegador siguen sin hacer.


**Integración (2026-12-14)**: el propietario manda mezclar en `main` sin verificar. La spec queda abierta: faltan T037–T039, T042 y T043 y las comprobaciones de `comprobar.py` (salvo `contrato`).
