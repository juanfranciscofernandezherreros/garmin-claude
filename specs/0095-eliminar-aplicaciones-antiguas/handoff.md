# Handoff de la spec 0095

- **Spec**: 0095-eliminar-aplicaciones-antiguas
- **Rama**: refactor/0095-eliminar-aplicaciones-antiguas
- **Copia oficial**: C:\Develop\garmin-claude\.claude\worktrees\spec-0095-eliminar-apps-antiguas
- **Agente emisor**: Claude Code
- **Agente receptor**: Codex
- **Estado**: verificación
- **Fase completada**: implementación y verificación de T001 a T034. Retiradas las apps del móvil, la del reloj, el HTML autocontenido, los snapshots y el modo sin conexión de React; constitución 5.0.0; guarda `comprobar.py retirado`; specs 0032–0035 y 0059 marcadas, 0089 y 0093 con la sustitución parcial; documentación regenerada.
- **Siguiente tarea autorizada**: T035 de `specs/0095-eliminar-aplicaciones-antiguas/tasks.md` (solo tras auditoría independiente aprobada y aprobación final del propietario)
- **Commit base**: f63d5a7
- **Aprobaciones**: el propietario aprobó `spec.md` el 2026-12-09 y el plan el 2026-12-09; ambas constan en el registro de `spec.md` y la aprobación del plan en `plan.md`.
- **Comprobaciones**: `comprobar.py ci` 19/19 obligatorias en OK (omitidas con motivo: `regresion` y `plan`); backend 215 pruebas, Vitest 91, Playwright 43, typecheck, lint, formato (con fin de línea automático) y build en OK; `specs`, `reglas`, `docs`, `git`, `topologia`, `contrato` y `retirado` en OK. Detalle en `informe-final.md`.
- **Bloqueos**: ninguno técnico. No verificado: revisión visual manual con la API real (la base local no se tocó). Sin push, PR, merge ni publicación sin el «pásalo» del propietario.
- **Fecha**: 2026-12-09

## Instrucciones de recepción

Auditoría independiente (spec 0086) del diff `git diff --stat origin/main...` y de `informe-final.md`. Comprobar `git status`, `git branch --show-current`, `git log --oneline origin/main..` y hooks activos. Puntos a mirar: que `proyeccion_vistas.py` da lo mismo que la implementación anterior (`evidencias/baseline.md`), que el OpenAPI no cambia, que `dashboard_al_dia.py` y los `.bat` solo sincronizan, que `comprobar.py retirado` no deja huecos y que los `ui/*.js` conservados solo sirven de referencia a las pruebas. No leer `.env`, `.garmin_tokens`, `data/`, PostgreSQL real ni datos personales; no sincronizar Garmin real ni escribir en Garmin Connect.
