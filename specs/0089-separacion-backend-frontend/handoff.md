# Handoff de la spec 0089

- **Spec**: 0089-separacion-backend-frontend
- **Rama**: refactor/0089-separacion-backend-frontend
- **Copia oficial**: C:\Develop\garmin-claude\.claude\worktrees\t015-continuacion-e603e9
- **Agente emisor**: Claude Code
- **Agente receptor**: Claude Code
- **Estado**: implementación
- **Fase completada**: base (T001–T012) y, de la historia 1, T013–T022
- **Siguiente tarea autorizada**: T023
- **Commit base**: a194063
- **Aprobaciones**: spec y plan aprobados por el propietario (registro de la spec)
- **Comprobaciones**: 124 pruebas de `backend/tests`, 7 del cliente HTTP y 7 de `frontend/tests/test_*.py` en OK; `specs`, `reglas`, `topologia` y `servidor` en OK; página de `build_dashboard.py` idéntica a la anterior; en el navegador, con datos inventados, 8 pestañas iguales a la actual (Notas y comidas solo difieren porque la página suelta no puede leerlas), 375 px y oscuro sin scroll ni errores. `docs` con el desfase conocido hasta T048 y `git` por el `core.hooksPath` del worktree. Sin ejecutar: `build_dashboard.py` con datos reales, apps y CI en GitHub
- **Bloqueos**: ninguno
- **Fecha**: 2026-12-08

## Instrucciones al agente receptor

- Seguir por T023 y marcar `[X]` solo lo verificado. El camino nuevo se activa con `GARMIN_LEGACY_DASHBOARD=0`.
- Leer `implementation-decisions.md` antes de crear código; sus decisiones son normativas.
- La rama está abierta en el worktree de la copia oficial; la carpeta principal quedó en `main`.
- La API nueva usa el puerto 5182, el mismo que `notas_local.py`: no arrancar las dos a la vez.
- No leer ni versionar `.env`, `.garmin_tokens`, `data/`, `dashboard.html`, logs ni datos reales. No sincronizar Garmin.
- No hacer push, PR, merge, etiqueta ni despliegue sin el «pásalo» del propietario.
- En el frontend conectado el pie dice «leídos de la API local» (antes, el nombre de la base) y no hay botón de sincronizar hasta T028.
