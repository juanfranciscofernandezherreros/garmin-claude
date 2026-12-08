# Handoff de la spec 0093

- **Spec**: 0093-modernizacion-frontend
- **Rama**: refactor/0093-modernizacion-frontend
- **Copia oficial**: C:\Develop\garmin-claude\.claude\worktrees\admiring-brahmagupta-332174
- **Agente emisor**: Claude Code
- **Agente receptor**: Claude Code
- **Estado**: implementación
- **Fase completada**: Web de React conectada al generador, la APK y el programa local; ver `evidencias/validacion-final.md`. La web anterior se conserva.
- **Siguiente tarea autorizada**: T007, la primera sin `[X]` (falta validar `npm ci` en CI).
- **Commit base**: c4d4d9c
- **Aprobaciones**: el propietario aprobó la spec y el plan revisado el 2026-12-08; autorizó continuar desde T003 y preparar esta transferencia. La comparación de actividades requiere conexión; en snapshot se muestra «Requiere conexión».
- **Comprobaciones**: ver `evidencias/validacion-final.md` y `evidencias/rendimiento-final.md`.
- **Bloqueos**: decisión del propietario sobre T060 (SC-007 aceptado como excepción el 2026-12-09); la prueba de referencia del backend depende de la fecha y falla desde el 09/12. No sincronizar ni escribir en Garmin; no abrir datos reales, `.env`, `.garmin_tokens`, `data/`, dashboard ni snapshots generados.
- **Fecha**: 2026-12-09

## Decisiones y límites vigentes

- PostgreSQL local no disponible mediante FastAPI debe producir un error claro; abrir un snapshot local muestra los últimos datos generados y su antigüedad.
- La comparación de actividades solo funciona conectada. En snapshot queda deshabilitada con «Requiere conexión» y sin peticiones ni cálculos.
- La constitución asigna a Codex análisis y planificación y a Claude Code implementación, pruebas, documentación y cierre.
- La checklist de requisitos permanece en 15/16 por el criterio de excluir detalles de implementación, cuya excepción fue aceptada por el propietario; no cambiar esa casilla sin nueva decisión.
- No marcar tareas como completadas sin evidencia ejecutada.
- Mantener la rama sin integrar. Push, PR, merge, etiquetas y despliegues requieren «pásalo».
