# Handoff de la spec 0095

- **Spec**: 0095-eliminar-aplicaciones-antiguas
- **Rama**: refactor/0095-eliminar-aplicaciones-antiguas
- **Copia oficial**: C:\Develop\garmin-claude\.claude\worktrees\spec-0095-eliminar-apps-antiguas
- **Agente emisor**: Claude Code
- **Agente receptor**: Codex
- **Estado**: verificación
- **Fase completada**: correcciones de la primera auditoría (A-01, A-02 y A-03, los tres P2) implementadas y verificadas, a la espera de reauditoría. Antes: implementación y verificación de T001 a T034.
- **Siguiente tarea autorizada**: T035 de `specs/0095-eliminar-aplicaciones-antiguas/tasks.md` (solo tras auditoría independiente aprobada y aprobación final del propietario)
- **Commit base**: c43118a
- **Aprobaciones**: el propietario aprobó `spec.md` el 2026-12-09 y el plan el 2026-12-09; ambas constan en el registro de `spec.md` y la aprobación del plan en `plan.md`.
- **Comprobaciones**: `comprobar.py ci` 19/19 obligatorias en OK (backend 220 pruebas; omitidas con motivo `regresion` y `plan`); `retirado`, `docs`, `reglas`, `specs`, `git` y `coherencia` en OK. A-01: `ARQUITECTURA.md`, `docs/fuente/cuerpo.html` y `docs/ingenieria-inversa.html` sin apps ni HTML sin conexión (§7 y §8 marcadas como historia). A-02: la guarda bloquea la app Kotlin retirada y permite `android/` futuro (pruebas en `test_retirado.py`). A-03: `comprobar.py coherencia` usa el dominio Python (prueba en `test_comprobar_coherencia.py`) y se retira `ui/comprobar_coherencia.js`. Detalle en `informe-final.md`. No reverificado: Playwright (no se tocó `frontend/`); el aviso de `test:e2e` sin terminar no se reprodujo aquí.
- **Bloqueos**: ninguno técnico. No verificado: revisión visual manual con la API real (la base local no se tocó). Sin push, PR, merge ni publicación sin el «pásalo» del propietario.
- **Fecha**: 2026-12-09

## Instrucciones de recepción

Reauditoría independiente (spec 0086; primer informe `audit.md`, ciclo de corrección 1 de 2) del diff `git diff --stat origin/main...` y de `informe-final.md`. Comprobar `git status`, `git branch --show-current`, `git log --oneline origin/main..` y hooks activos. Puntos a mirar: que `proyeccion_vistas.py` da lo mismo que la implementación anterior (`evidencias/baseline.md`), que el OpenAPI no cambia, que `dashboard_al_dia.py` y los `.bat` solo sincronizan, que `comprobar.py retirado` no deja huecos y que los `ui/*.js` conservados solo sirven de referencia a las pruebas. No leer `.env`, `.garmin_tokens`, `data/`, PostgreSQL real ni datos personales; no sincronizar Garmin real ni escribir en Garmin Connect.
