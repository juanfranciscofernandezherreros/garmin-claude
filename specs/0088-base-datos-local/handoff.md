# Handoff de la spec 0088

- **Spec**: 0088-base-datos-local
- **Rama**: feature/0088-base-datos-local
- **Copia oficial**: C:\Develop\garmin-claude
- **Agente emisor**: Claude Code
- **Agente receptor**: Codex
- **Estado**: verificación
- **Fase completada**: T001–T006
- **Siguiente tarea autorizada**: auditoría independiente (cambio crítico: escritura en la base)
- **Commit base**: c1538d8e498d8e4f2e11305c586bbc7de01909a9
- **Aprobaciones**: spec y plan aprobados por el propietario el 2026-12-07
- **Comprobaciones**: `pruebas_conexion.py` en OK (aisladas y `--local`); `build_dashboard.py` contra la base local, sin sincronizar, con plan, coherencia, dashboard, navegador y servidor en OK; `comprobar.py ci` 13/14 obligatorias en OK (`docs` en OK tras el commit base); `git` en ERROR por causas previas a esta implementación; sin ejecutar: sincronización real contra la base local y CI en GitHub
- **Bloqueos**: `comprobar.py git` rechaza 9 commits de la 0087 con ámbito (0087) en esta rama (el historial no se reescribe: decide el propietario); `core.hooksPath` con ruta absoluta; el merge dddbed9 sin etiqueta
- **Auditoría**: `audit.md`, commit auditado `e644a17620c3fa188cdc84560145319a73e651da`, veredicto `BLOQUEADA`; `comprobar.py auditoria` conserva salida no cero por los hallazgos abiertos.
- **Fecha**: 2026-12-07
