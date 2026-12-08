# Handoff de la spec 0089

- **Spec**: 0089-separacion-backend-frontend
- **Rama**: refactor/0089-separacion-backend-frontend
- **Copia oficial**: C:\Develop\garmin-claude\.claude\worktrees\t015-continuacion-e603e9
- **Agente emisor**: Claude Code
- **Agente receptor**: Claude Code
- **Estado**: implementación
- **Fase completada**: base (T001–T012) y, de la historia 1, T013–T017 y T022
- **Siguiente tarea autorizada**: T018
- **Commit base**: ec6d950
- **Aprobaciones**: spec y plan aprobados por el propietario (registro de la spec)
- **Comprobaciones**: 124 pruebas de `backend/tests` en OK; `specs`, `reglas` y `topologia` en OK; arranque real de la API (`health` y rechazo sin cabecera). `docs` con el desfase conocido hasta T048. `git` falla solo porque el worktree impone `core.hooksPath` absoluto (el propietario autorizó seguir). Sin ejecutar: navegador, `build_dashboard.py`, apps y CI
- **Bloqueos**: ninguno
- **Fecha**: 2026-12-08

## Instrucciones al agente receptor

- Seguir por T018 y marcar `[X]` solo lo verificado.
- Leer `implementation-decisions.md` antes de crear código; sus decisiones son normativas.
- La rama está abierta en el worktree de la copia oficial; la carpeta principal quedó en `main`.
- La API nueva usa el puerto 5182, el mismo que `notas_local.py`: no arrancar las dos a la vez hasta T021.
- No leer ni versionar `.env`, `.garmin_tokens`, `data/`, `dashboard.html`, logs ni datos reales. No sincronizar Garmin.
- No hacer push, PR, merge, etiqueta ni despliegue sin el «pásalo» del propietario.
