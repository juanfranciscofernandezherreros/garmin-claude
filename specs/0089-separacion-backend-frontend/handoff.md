# Handoff de la spec 0089

- **Spec**: 0089-separacion-backend-frontend
- **Rama**: refactor/0089-separacion-backend-frontend
- **Copia oficial**: C:\Develop\garmin-claude
- **Agente emisor**: Codex
- **Agente receptor**: Claude Code
- **Estado**: implementación
- **Fase completada**: especificación, aprobación de spec y plan, investigación, modelo de datos, contrato API, decisiones normativas, 55 tareas y análisis formal final
- **Siguiente tarea autorizada**: T001
- **Commit base**: 59e2bef9d3fcb7c0854e23569006ab590e77be5a
- **Aprobaciones**: spec y plan aprobados por el propietario; implementación autorizada al recibir este handoff
- **Comprobaciones**: hooks Git activos; formato de tareas OK; `comprobar.py specs` valida specs, reglas y Git; persiste el desfase previo de `docs/ingenieria-inversa.html`
- **Bloqueos**: ninguno para iniciar; el desfase de `docs/ingenieria-inversa.html` debe resolverse durante T048 antes del cierre
- **Fecha**: 2026-12-08

## Instrucciones al agente receptor

- Implementar las tareas en orden desde T001 y marcar `[X]` solo después de verificar cada una.
- Leer `implementation-decisions.md` antes de crear código; sus decisiones son normativas.
- Mantener backend en `127.0.0.1:5182`, frontend estático en `127.0.0.1:5180`, API `/api/v1/` y snapshots offline según el contrato.
- No leer ni versionar `.env`, `.garmin_tokens`, `data/`, `dashboard.html`, logs ni artefactos con datos reales.
- No sincronizar Garmin ni escribir en Garmin Connect sin confirmación explícita.
- No hacer push, PR, merge, etiqueta ni despliegue sin el «pásalo» del propietario.
- Al terminar, verificar, commitear y preparar un nuevo handoff dirigido a Codex para auditoría o cierre.
