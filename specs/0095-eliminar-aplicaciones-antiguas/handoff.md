# Handoff de la spec 0095

- **Spec**: 0095-eliminar-aplicaciones-antiguas
- **Rama**: refactor/0095-eliminar-aplicaciones-antiguas
- **Copia oficial**: C:\Develop\garmin-claude\.claude\worktrees\spec-0095-eliminar-apps-antiguas
- **Agente emisor**: Codex
- **Agente receptor**: Claude Code
- **Estado**: implementación
- **Fase completada**: análisis, especificación aprobada, plan aprobado, tareas y análisis de coherencia completados. Solo documentación SDD; no se ha iniciado la implementación.
- **Siguiente tarea autorizada**: T001 de `specs/0095-eliminar-aplicaciones-antiguas/tasks.md`
- **Commit base**: 256c296
- **Aprobaciones**: el propietario aprobó `spec.md` el 2026-12-09 y el plan el 2026-12-09; ambas constan en el registro de `spec.md` y la aprobación del plan en `plan.md`.
- **Comprobaciones**: `comprobar.py specs`, `comprobar.py reglas`, `comprobar.py git` y `git diff --check` en OK; `comprobar.py docs` informa que `docs/ingenieria-inversa.html` está desalineado y requiere regeneración. Validación mecánica: 168 rutas de inventario y 168 filas de matriz, sin rutas faltantes; 35 tareas con IDs únicos secuenciales. No se ejecutaron pruebas de producto.
- **Bloqueos**: antes de borrar, completar T001 y T002; T003 debe actualizar la constitución a v5.0.0 antes de retirar funcionalidades, para resolver el conflicto actual de los principios VI y VII. Sin push, PR, merge ni publicación sin el «pásalo» del propietario.
- **Fecha**: 2026-12-09

## Instrucciones de recepción

Antes de implementar, comprobar `git status`, `git branch --show-current`, `git log --oneline origin/main..`, hooks activos y que esta misma copia está en la rama indicada. Leer `spec.md`, `plan.md`, `tasks.md`, `research.md`, `quickstart.md` y `matriz-trazabilidad.md`; verificar las dos aprobaciones y empezar por T001. No borrar clientes hasta que la matriz y la referencia sintética estén completas y la actualización constitucional de T003 esté aplicada y verificada. Preservar Garmin Connect, `/api/v1/vistas`, Swagger local, cálculos, las diez secciones React y la caché/ETag. No leer `.env`, `.garmin_tokens`, `data/`, PostgreSQL real ni datos personales; no sincronizar Garmin real ni escribir en Garmin Connect.
