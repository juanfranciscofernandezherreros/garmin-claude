# Tareas: Flujo de handoff verificable entre agentes

**Rama**: `feature/0084-flujo-handoff`

## Fase 1: Preparación

- [ ] T001 Revisar `comprobar.py`, `.githooks/`, `AGENTS.md` y las reglas SDD/Git para identificar puntos de integración del validador.
- [ ] T002 Definir el esquema obligatorio de `handoff.md` y los estados de fase en `specs/0084-flujo-handoff/`.
- [ ] T003 Documentar decisiones y límites en `research.md` y `quickstart.md`.

## Fase 2: Validador de transferencia

- [ ] T004 Implementar en `comprobar.py` la entrada `transferencia` en modo solo lectura.
- [ ] T005 Validar rama, copia oficial, estado Git, commit base y worktrees activos.
- [ ] T006 Validar hooks, aprobaciones, estado de spec/plan y siguiente tarea pendiente.
- [ ] T007 Emitir errores accionables y códigos de salida estables sin modificar archivos.

## Fase 3: Integración documental

- [ ] T008 Crear la plantilla o ejemplo de `handoff.md` con los campos obligatorios.
- [ ] T009 Actualizar `AGENTS.md`, `.claude/rules/sdd.md` y `CLAUDE.md` para exigir el validador antes de transferir.
- [ ] T010 Actualizar `README.md`, `ARQUITECTURA.md` y `docs/fuente/` con el flujo y los estados.

## Fase 4: Pruebas aisladas

- [ ] T011 Probar handoff válido en una copia limpia con Codex y Claude.
- [ ] T012 Probar rama incorrecta, cambios ajenos, hooks ausentes, aprobación faltante y tarea obsoleta.
- [ ] T013 Probar worktrees concurrentes y copia de prueba no registrada.
- [ ] T014 Confirmar que ningún escenario modifica `main`, publica ni toca datos sensibles.

## Fase 5: Cierre

- [ ] T015 Actualizar `docs/criterios.md`, `docs/fuente/historial.json` y `specs/README.md` si corresponde.
- [ ] T016 Ejecutar comprobaciones `coherencia`, `docs`, `specs` y `git`, y regenerar documentación.
- [ ] T017 Validar todos los criterios de éxito, cerrar la spec y crear el commit final.

## Dependencias

T001–T003 → T004–T007 → T008–T010 → T011–T014 → T015–T017.

## Estrategia

Primero el contrato y el validador mínimo; después documentación y pruebas negativas; por último el cierre. No se implementa orquestación automática.
