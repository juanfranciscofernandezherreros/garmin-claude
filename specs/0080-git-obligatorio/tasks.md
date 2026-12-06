---

description: "Tareas de la spec 0080: la política de Git se cumple sola"
---

# Tareas: La política de Git se cumple sola

**Entrada**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md), [quickstart.md](quickstart.md) | **Rama**: `feature/0080-git-obligatorio`

**Organización**: por historia; `[X]` solo lo verificado; commit al terminar cada fase con `feat(0080): …` o `docs(0080): …`.

## Fase 1: Preparación

- [X] T001 Commit de la spec y el plan (`docs(0080): spec y plan de la política de Git automática`)

## Fase 2: Base

- [X] T002 Expresiones de rama y mensaje en `.claude/rules/git.md` (decisión 2 de `research.md`), con la prohibición de `--no-verify` sin autorización

## Fase 3: Historia 1 - Git rechaza lo que incumple (P1) 🎯

- [X] T003 [US1] `.githooks/pre-commit`, `.githooks/commit-msg` y `.githooks/pre-push` (`sh`, mensajes en español), según la decisión 1
- [X] T004 [US1] Verificar SC-001 (paso 1 de `quickstart.md`) y commit `feat(0080): hooks de Git de la política`

## Fase 4: Historia 2 - Claude no edita fuera de una rama de cambio (P1)

- [X] T005 [US2] `.claude/hooks/rama-del-cambio.sh` y `.claude/settings.json` (`PreToolUse`, `Edit|Write|NotebookEdit`), según la decisión 3, con el skill `update-config`
- [X] T006 [US2] Verificar SC-002 (paso 2) y commit `feat(0080): bloqueo de ediciones fuera de una rama de cambio`

## Fase 5: Historia 3 - La comprobación avisa (P1)

- [X] T007 [US3] `comprobar.py`: `git()`, modo `git` y llamada desde `specs()`, según la decisión 4 (resuelve 0078/P1)
- [X] T008 [US3] Verificar SC-003 (paso 3) y commit `feat(0080): comprobar.py git`; 0078/P1 → `hecho (spec 0080, T008)`

## Fase 6: Historia 4 - Spec Kit crea la rama (P2)

- [X] T009 [US4] `specify extension add git`; `git-config.yml` (decisión 5); los 5 `speckit-git-*` a `~/.claude/skills/`; `.specify/extensions/.cache/` a `.gitignore`
- [X] T010 [US4] Verificar SC-004 (paso 4) y commit `feat(0080): extensión git de Spec Kit`; 0076/B2 → `hecho (spec 0080, T010)`

## Fase 7: Proceso y textos

- [X] T011 [P] `git.md` (las cuatro capas, el paso `git switch --detach origin/main` y `GIT_BRANCH_NAME` antes de `/speckit-specify`), `sdd.md` (paso 0), `pasar-a-main.md` (`comprobar.py git` y `core.hooksPath`)
- [X] T012 [P] Constitución 2.1.0 (VIII con los mecanismos), `CLAUDE.md` (≤ 40 líneas), `README.md` («Si algo falla»: commit rechazado) y `specs/README.md` (estado del producto)
- [X] T013 Commit `docs(0080): proceso y textos de la política automática`

## Fase N: Registro y cierre (fija)

- [X] T014 `ARQUITECTURA.md` y `docs/fuente/` (ficheros nuevos, modo `git`, regla) y `python docs/generar.py`
- [ ] T015 `comprobar.py specs` en OK (con `git` en la copia de trabajo, con los hooks activados solo para la prueba si hace falta); generación sin sincronizar en OK; navegador: basta `navegador: OK`
- [ ] T016 `CHANGELOG.md`, `docs/criterios.md` (SC-001 a SC-005) y `docs/fuente/historial.json`
- [ ] T017 Pendientes revisados (P1 sigue `pendiente`); `**Estado**: cerrada` y línea de cierre; commit `docs(0080): documentación y cierre de la spec`
- [ ] T018 Enseñar ficheros, commits y comprobaciones y pedir autorización (la integración, `core.hooksPath` en la carpeta principal y la etiqueta, con el «pásalo»; SC-005 en la carpeta principal tras activar)
