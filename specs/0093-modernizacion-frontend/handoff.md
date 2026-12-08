# Handoff de la spec 0093

- **Spec**: 0093-modernizacion-frontend
- **Rama**: refactor/0093-modernizacion-frontend
- **Copia oficial**: C:\Develop\garmin-claude\.claude\worktrees\admiring-brahmagupta-332174
- **Agente emisor**: Claude Code
- **Agente receptor**: Claude Code
- **Estado**: implementación
- **Fase completada**: Fase 1 (T001–T006) verificada; la página no ha cambiado.
- **Siguiente tarea autorizada**: T007, crear el proyecto React/Vite en `frontend/`. Antes de T011 hace falta la decisión del propietario sobre los datos sin forma en OpenAPI (inventario, «Hallazgos»).
- **Commit base**: c4d4d9c
- **Aprobaciones**: el propietario aprobó la spec y el plan revisado el 2026-12-08; autorizó continuar desde T003 y preparar esta transferencia. La comparación de actividades requiere conexión; en snapshot se muestra «Requiere conexión».
- **Comprobaciones**: ver la evidencia de T003–T006 en `tasks.md`. No hay pruebas de React porque aún no existe.
- **Bloqueos**: ninguno para T007. Pendientes de decisión: tipos de OpenAPI (antes de T011), repetibilidad de SC-007 (antes de la primera comparación) y T039/T040 sin capacidad que migrar. No sincronizar ni escribir en Garmin; no abrir datos reales, `.env`, `.garmin_tokens`, `data/`, dashboard ni snapshots generados.
- **Fecha**: 2026-12-08

## Decisiones y límites vigentes

- PostgreSQL local no disponible mediante FastAPI debe producir un error claro; abrir un snapshot local muestra los últimos datos generados y su antigüedad.
- La comparación de actividades solo funciona conectada. En snapshot queda deshabilitada con «Requiere conexión» y sin peticiones ni cálculos.
- La constitución asigna a Codex análisis y planificación y a Claude Code implementación, pruebas, documentación y cierre. La implementación de producto (React) no ha comenzado.
- La checklist de requisitos permanece en 15/16 por el criterio de excluir detalles de implementación, cuya excepción fue aceptada por el propietario; no cambiar esa casilla sin nueva decisión.
- La primera tarea pendiente es T007; no marcar tareas como completadas sin evidencia ejecutada.
- Al crear `frontend/package.json` (T007), no poner `"type": "module"` sin revisar las pruebas `.js` actuales, que usan `require`.
- Mantener la rama sin integrar. Push, PR, merge, etiquetas y despliegues requieren «pásalo».
