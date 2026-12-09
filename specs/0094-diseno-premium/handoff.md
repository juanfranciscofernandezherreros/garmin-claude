# Handoff de la spec 0094

- **Spec**: 0094-diseno-premium
- **Rama**: fix/0094-auditoria-accesibilidad
- **Copia oficial**: C:\Develop\garmin-claude\.claude\worktrees\admiring-brahmagupta-332174
- **Agente emisor**: Claude Code
- **Agente receptor**: Codex
- **Estado**: verificación
- **Fase completada**: corrección del primer ciclo tras la auditoría BLOQUEADA del commit 83baa3e (A-01 y A-02). La implementación de la spec ya está en `main` (PR #71 y #72, etiquetas `v2026.12.09-2` y `-3`); esta rama solo contiene la corrección. Ciclo de corrección 1 de 2.
- **Siguiente tarea autorizada**: T046 (T040 ya marcada) se vuelve a cerrar tras una auditoría APROBADA. Codex solo reaudita, no implementa.
- **Commit base**: 930f22d
- **Aprobaciones**: spec, plan y excepciones de los principios VI y VII aprobadas por el propietario (registro de `spec.md`); Hoy aprobado (T015) y en claro y móvil (T036 y T037); regresión de rendimiento aceptada (T041). Esta corrección no está publicada: sin push, PR ni merge sin el «pásalo» del propietario.
- **Comprobaciones**: `typecheck`, `lint`, `format:check` (con fin de línea automático), 106 pruebas, 44 e2e con axe en claro y oscuro (incluye `accesibilidad-manual.spec.ts`), `build` y `build:offline` en OK; `comprobar.py specs`, `reglas` y `docs` en OK. `comprobar.py ci` se ejecutó después (18/18 obligatorias en OK, 2026-12-09); no se ha ejecutado el generador ni nada de Cordova, Android o Connect IQ.
- **Bloqueos**: A-01 se resuelve en parte: `evidencias/accesibilidad.md` y `accesibilidad-datos.json` recogen la revisión técnica con el navegador real (teclado, foco, regiones, nombres, diálogo, gráficas, movimiento, reflujo y táctil) y las correcciones hechas (encabezados, anillo de foco en fechas, `aria-modal` y foco devuelto, 24 px). Lector de pantalla real: probado por el propietario con Narrador y Chrome el 2026-12-09, cinco puntos «bien», registrados en la tabla de `evidencias/accesibilidad.md`; T040 y P6 marcados. La spec sigue `en curso` hasta la reauditoría. A-02: este handoff sustituye al anterior (receptor Codex, estado verificación, fase y siguiente tarea al día). La copia principal `C:\Develop\garmin-claude` tiene 258 cambios locales sin relación (saltos de línea y capturas sin versionar) y no se ha tocado: por eso la copia oficial es este worktree, limpio sobre `origin/main`. El archivo `audit.md` de Codex sigue sin versionar en la copia principal.
- **Fecha**: 2026-12-09

## Qué debe reauditar Codex
- `specs/0094-diseno-premium/evidencias/accesibilidad.md` y `accesibilidad-datos.json` (reproducible con `node frontend/tests/visual/revision-accesibilidad.mjs` tras `npm run build`).
- El diff de `frontend/src/` entre 83baa3e y este commit: `KpiCard.tsx`, `AgendaPage.tsx`, `Drawer.tsx`, `AppLayout.tsx`, `theme.css`, `HoyPage.tsx` y `Marcas.tsx`; y las pruebas `accesibilidad-manual.spec.ts`.
- Estado de `spec.md` (en curso), `tasks.md` (T046 sin marcar) y `informe-final.md`.
- Decisión del propietario pendiente sobre cómo tratar que la implementación ya esté integrada en `main` antes de la auditoría.

## Para la tercera verificación (ciclo de corrección 2 de 2)
- A-02 y A-03: `informe-final.md`, `spec.md`, `tasks.md` y este handoff coinciden; `comprobar.py ci` consta ejecutado (18/18 obligatorias, 2026-12-09).
- **A-01**: el propietario dio el resultado de los cinco puntos de la prueba con lector real (Narrador y Chrome, todos «bien») y está en la tabla de `evidencias/accesibilidad.md`. Es testimonio del propietario, no una grabación: Claude no ejecutó el lector. T040 y P6 están marcados con esa referencia.
- El `audit.md` anterior (BLOQUEADA, commit 350bb48) queda versionado para conservar el historial; sobrescríbelo con el nuevo informe.
