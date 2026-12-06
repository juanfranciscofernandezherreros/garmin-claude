---

description: "Tareas de la spec 0079: CLAUDE.md corto como memoria técnica"
---

# Tareas: CLAUDE.md corto como memoria técnica

**Entrada**: [spec.md](spec.md) y [plan.md](plan.md) | **Rama**: `docs/0079-claude-md-corto`

**Organización**: por historia; `[X]` solo lo verificado; commit al terminar cada fase con `docs(0079): …`.

## Fase 1: Preparación

- [X] T001 Commit de la spec y el plan (`docs(0079): spec y plan del CLAUDE.md corto`)

## Fase 2: Historias 2 y 3 - No se pierde nada y un solo sitio que manda (P1)

- [X] T002 [US2] [US3] `.specify/memory/constitution.md` a 2.0.0: gobierno (manda la constitución), I, III, VII y restricciones con lo que sale de `CLAUDE.md` (tabla del plan), e informe
- [X] T003 [P] [US3] `.claude/rules/sdd.md` y `.claude/rules/pasar-a-main.md`: quién manda y la cita de `CLAUDE.md`
- [X] T004 [P] [US3] `specs/README.md`: quién manda y sección «Estado del producto» (FR-005)

## Fase 3: Historia 1 - Memoria técnica de una pantalla (P1) 🎯

- [X] T005 [US1] `CLAUDE.md`: el borrador aprobado, con la última línea literal
- [X] T006 [US1] [US2] Verificar SC-001 (≤ 40 líneas) y SC-002 (cada fila de la tabla del plan, en su sitio) y SC-003 (`git grep` de «mandan `CLAUDE.md`»); commit `docs(0079): CLAUDE.md corto y constitución 2.0.0`

## Fase N: Registro y cierre (fija)

- [ ] T007 `docs/fuente/ficheros.json`, `docs/fuente/cuerpo.html` y `ARQUITECTURA.md`: qué es ahora `CLAUDE.md` y la constitución
- [ ] T008 `comprobar.py specs` en OK; `git diff --stat main` sin código; `build_dashboard.py` sin sincronizar en OK (SC-004); navegador: basta `navegador: OK`
- [ ] T009 `CHANGELOG.md`, `docs/criterios.md` (SC-001 a SC-004), `docs/fuente/historial.json` y `python docs/generar.py`
- [ ] T010 Pendientes revisados (P1 sigue `pendiente`); `**Estado**: cerrada` y línea de cierre; commit `docs(0079): documentación y cierre de la spec`
- [ ] T011 Enseñar ficheros, commits y comprobaciones y pedir autorización (la integración y la etiqueta, con el «pásalo»)
