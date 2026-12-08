# Handoff de la spec 0093

- **Spec**: 0093-modernizacion-frontend
- **Rama**: refactor/0093-modernizacion-frontend
- **Copia oficial**: C:\Develop\garmin-claude\.claude\worktrees\admiring-brahmagupta-332174
- **Agente emisor**: Codex
- **Agente receptor**: Claude Code
- **Estado**: tareas preparadas
- **Fase completada**: spec y plan revisados y aprobados; tareas y análisis de coherencia completados; T001 y T002 verificadas.
- **Siguiente tarea autorizada**: T003, preparar fixtures sintéticos mínimos y completos en `frontend/tests/fixtures/`.
- **Commit base**: aff0206
- **Aprobaciones**: el propietario aprobó la spec y el plan revisado el 2026-12-08; autorizó continuar desde T003 y preparar esta transferencia. La comparación de actividades requiere conexión; en snapshot se muestra «Requiere conexión».
- **Comprobaciones**: rama correcta; hooks Git activos en `.githooks`; `comprobar.py git` y `git diff --check` en OK. `comprobar.py specs`: specs y reglas en OK; `comprobar.py docs` falla por `docs/ingenieria-inversa.html` desalineado, fallo preexistente. Solo T001 y T002 están verificadas; no se ejecutaron pruebas funcionales.
- **Bloqueos**: ninguno para iniciar T003. No implementar antes de confirmar este handoff y las aprobaciones. No sincronizar ni escribir en Garmin; no abrir datos reales, `.env`, `.garmin_tokens`, `data/`, dashboard ni snapshots generados.
- **Fecha**: 2026-12-08

## Decisiones y límites vigentes

- PostgreSQL local no disponible mediante FastAPI debe producir un error claro; abrir un snapshot local muestra los últimos datos generados y su antigüedad.
- La comparación de actividades solo funciona conectada. En snapshot queda deshabilitada con «Requiere conexión» y sin peticiones ni cálculos.
- La constitución asigna a Codex análisis y planificación y a Claude Code implementación, pruebas, documentación y cierre. La implementación de producto no ha comenzado.
- La checklist de requisitos permanece en 15/16 por el criterio de excluir detalles de implementación, cuya excepción fue aceptada por el propietario; no cambiar esa casilla sin nueva decisión.
- La primera tarea pendiente es T003; no marcar tareas como completadas sin evidencia ejecutada.
- Mantener la rama sin integrar. Push, PR, merge, etiquetas y despliegues requieren «pásalo».
