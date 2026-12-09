# Handoff de la spec 0095

- **Spec**: 0095-eliminar-aplicaciones-antiguas
- **Rama**: refactor/0095-eliminar-aplicaciones-antiguas
- **Copia oficial**: C:\Develop\garmin-claude\.claude\worktrees\spec-0095-eliminar-apps-antiguas
- **Agente emisor**: Claude Code
- **Agente receptor**: Codex
- **Estado**: verificación
- **Fase completada**: segunda corrección de A-01 (filas `frontend/` y `app/` de `ARQUITECTURA.md`) hecha; A-02 y A-03 ya figuraban como corregidos. A la espera de la nueva reauditoría. Antes: implementación y verificación de T001 a T034.
- **Siguiente tarea autorizada**: T035 de `specs/0095-eliminar-aplicaciones-antiguas/tasks.md` (solo tras auditoría independiente aprobada y aprobación final del propietario)
- **Commit base**: 511c6e0
- **Aprobaciones**: el propietario aprobó `spec.md` el 2026-12-09 y el plan el 2026-12-09; ambas constan en el registro de `spec.md` y la aprobación del plan en `plan.md`.
- **Comprobaciones**: `comprobar.py ci` 19/19 obligatorias en OK (backend 220 pruebas; omitidas con motivo `regresion` y `plan`); `docs`, `retirado`, `reglas`, `specs` y `git` en OK. A-01: `ARQUITECTURA.md` describe `montaje.py` como compilador de React conectado en `frontend/dist/` y `app/` con la API local como única fuente; las referencias a la web anterior quedan en §7 y §8. `docs/ingenieria-inversa.html` regenerado. Detalle en `informe-final.md`. No reverificado: Playwright (no se tocó `frontend/`).
- **Bloqueos**: ninguno técnico. No verificado: revisión visual manual con la API real (la base local no se tocó). Sin push, PR, merge ni publicación sin el «pásalo» del propietario.
- **Fecha**: 2026-12-09

## Instrucciones de recepción

Reauditoría independiente (spec 0086; primer informe `audit.md`, ciclo de corrección 2 de 2) del diff `git diff --stat origin/main...` y de `informe-final.md`. Comprobar `git status`, `git branch --show-current`, `git log --oneline origin/main..` y hooks activos. Puntos a mirar: que `proyeccion_vistas.py` da lo mismo que la implementación anterior (`evidencias/baseline.md`), que el OpenAPI no cambia, que `dashboard_al_dia.py` y los `.bat` solo sincronizan, que `comprobar.py retirado` no deja huecos y que los `ui/*.js` conservados solo sirven de referencia a las pruebas. No leer `.env`, `.garmin_tokens`, `data/`, PostgreSQL real ni datos personales; no sincronizar Garmin real ni escribir en Garmin Connect.
