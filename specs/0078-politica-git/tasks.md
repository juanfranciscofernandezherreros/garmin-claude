---

description: "Tareas de la spec 0078: política de Git en la constitución"
---

# Tareas: Política de Git en la constitución

**Entrada**: documentos de diseño de `specs/0078-politica-git/` ([plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [quickstart.md](quickstart.md))

**Requisitos previos**: spec.md y plan.md aprobados (2026-12-06); rama `docs/0078-politica-git`

**Pruebas**: las del [quickstart.md](quickstart.md); no hay código que probar.

**Organización**: por historia de usuario. Se marcan `[X]` solo después de verificarlas. Commit al terminar cada fase, con `docs(0078): …` (política nueva, SC-005).

## Formato: `[ID] [P?] [Historia] Descripción`

- **[P]**: se puede hacer en paralelo (otros ficheros, sin dependencias)
- **[Historia]**: US1 (rama por cambio), US2 (commits y autorización), US3 (nada se pierde)

---

## Fase 1: Preparación

- [X] T001 Commit de la spec y el plan en `docs/0078-politica-git` (`docs(0078): spec y plan de la política de Git`), sin subir

---

## Fase 2: Base (bloquea el resto)

**Objetivo**: la política escrita en un solo sitio (principio V).

- [X] T002 Crear `.claude/rules/git.md` (sin `paths:`, se aplica siempre) con: comprobación previa y cambios ajenos, rama por cambio y su nombre, creación en una copia de trabajo, commits y Conventional Commits, resumen y autorización, etiquetas, comandos destructivos, extensión `git` de Spec Kit y el flujo de 13 pasos (decisiones 3–7 de `research.md`)

**Punto de control**: `git.md` cubre las 18 reglas y el flujo de la petición

---

## Fase 3: Historias 1, 2 y 3 en la constitución y las reglas (Prioridad: P1) 🎯 Mínimo viable

**Objetivo**: todos los ficheros del proceso dicen lo mismo que `git.md` (FR-001 a FR-006).

**Prueba independiente**: lectura cruzada del paso 2 de `quickstart.md`.

- [X] T003 [US1] [US2] [US3] `.specify/memory/constitution.md` a 1.1.0: principio VIII (resumen de `git.md` con las 18 reglas y el flujo), III remite al VIII, «Flujo de trabajo» con la rama como paso 0, gobierno con `git.md`, informe de sincronización y fecha
- [X] T004 [P] [US2] `CLAUDE.md`: «Commits y GitHub» con la política (commits en la rama sí; push, PR, merge y etiquetas con autorización; Conventional Commits en español) y `git.md` en la tabla de reglas
- [X] T005 [P] [US2] [US3] `.claude/rules/pasar-a-main.md`: resumen antes del «pásalo», commit con Conventional Commits, etiqueta tras el merge y comandos destructivos según `git.md`
- [X] T006 [P] [US1] `.claude/rules/sdd.md`: paso 0, la rama del cambio antes de `/speckit-specify`
- [X] T007 [P] [US2] `.claude/skills/dashboard-al-dia/SKILL.md` y `.specify/templates/overrides/tasks-template.md`: la frase de los commits, según `git.md`
- [X] T008 Verificar SC-001 y SC-002 (pasos 1 y 2 de `quickstart.md`) y commit `docs(0078): política de Git en la constitución y las reglas`

**Punto de control**: 0 contradicciones en la lectura cruzada

---

## Fase N: Registro y cierre (fija)

- [X] T009 `docs/fuente/reglas.json` y `ARQUITECTURA.md` con la regla `git.md` (FR-008)
- [X] T010 `comprobar.py specs` (con `reglas` y `docs`) en OK (SC-003); `coherencia` no aplica
- [X] T011 SC-004: `git diff --stat main` sin `.py`, `.js`, `.bat`, `.kt` ni `.mc`, y `build_dashboard.py` sin sincronizar con todo en OK
- [X] T012 Navegador: el cambio no toca la interfaz; basta `navegador: OK` de T011
- [X] T013 `CHANGELOG.md`: entrada de la spec 0078
- [X] T014 `docs/criterios.md` (SC-001 a SC-005), `docs/fuente/historial.json` y `python docs/generar.py`; `comprobar.py specs` en OK
- [X] T015 Pendientes revisados en `spec.md` (P1 sigue `pendiente`); no resuelve pendientes de otras specs
- [X] T016 `**Estado**: cerrada` y línea de cierre en el registro; commit `docs(0078): cierre de la spec`
- [X] T017 SC-005: enseñar ficheros, commits y comprobaciones y pedir autorización (la integración y la etiqueta, con el «pásalo», según `pasar-a-main.md`; no son tareas de la spec)

---

## Dependencias y orden

- T001 primero; T002 antes de la fase 3 (los demás ficheros citan `git.md`)
- T003 a T007 tocan ficheros distintos ([P]), pero todos dependen de T002; T008 al final de la fase
- Registro y cierre al final; T017 después de cerrar

## Estrategia

1. T001–T002: la regla, que es la fuente.
2. T003–T008: el resto del proceso alineado. **Mínimo viable.**
3. T009–T016: documentación y cierre.
4. T017: resumen y autorización; la etiqueta solo con el «pásalo».

## Notas

- Commits en la rama sin pedirlos (decisión del usuario en esta spec); push, PR, merge y etiqueta solo con el «pásalo»
- No toca Garmin, Supabase ni código
