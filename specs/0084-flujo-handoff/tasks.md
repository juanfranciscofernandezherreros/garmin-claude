# Tareas: Flujo de handoff verificable entre agentes

**Rama**: `feature/0084-flujo-handoff`

## Fase 1: Preparación

- [X] T001 Revisar `comprobar.py`, `.githooks/`, `AGENTS.md` y las reglas SDD/Git para identificar puntos de integración del validador.
- [X] T002 Definir el esquema obligatorio de `handoff.md` y los estados de fase en `specs/0084-flujo-handoff/`.
- [X] T003 Documentar decisiones y límites en `research.md` y `quickstart.md`.

## Fase 2: Validador de transferencia

- [X] T004 Implementar en `comprobar.py` la entrada `transferencia` en modo solo lectura.
- [X] T005 Validar rama, copia oficial, estado Git, commit base y worktrees activos.
- [X] T006 Validar hooks, aprobaciones, estado de spec/plan y siguiente tarea pendiente.
- [X] T007 Emitir errores accionables y códigos de salida estables sin modificar archivos.

## Fase 3: Integración documental

- [X] T008 Crear la plantilla o ejemplo de `handoff.md` con los campos obligatorios.
- [X] T009 Actualizar `AGENTS.md`, `.claude/rules/sdd.md` y `CLAUDE.md` para exigir el validador antes de transferir.
- [X] T010 Actualizar `README.md`, `ARQUITECTURA.md` y `docs/fuente/` con el flujo y los estados.

## Fase 4: Pruebas aisladas

- [X] T011 Probar handoff válido en una copia limpia con Codex y Claude.
- [X] T012 Probar rama incorrecta, cambios ajenos, hooks ausentes, aprobación faltante y tarea obsoleta.
- [X] T013 Probar worktrees concurrentes y copia de prueba no registrada.
- [X] T014 Confirmar que ningún escenario modifica `main`, publica ni toca datos sensibles.

## Fase 5: Cierre

- [ ] T015 Actualizar `docs/criterios.md`, `docs/fuente/historial.json` y `specs/README.md` si corresponde.
- [ ] T016 Ejecutar comprobaciones `coherencia`, `docs`, `specs` y `git`, y regenerar documentación.
- [ ] T017 Validar todos los criterios de éxito, cerrar la spec y crear el commit final.

## Dependencias

T001–T003 → T004–T007 → T008–T010 → T011–T014 → T015–T017.

## Estrategia

Primero el contrato y el validador mínimo; después documentación y pruebas negativas; por último el cierre. No se implementa orquestación automática.
