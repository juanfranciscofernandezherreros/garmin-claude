# Handoff de la spec 0089

- **Spec**: 0089-separacion-backend-frontend
- **Rama**: refactor/0089-separacion-backend-frontend
- **Copia oficial**: C:\Develop\garmin-claude\.claude\worktrees\t015-continuacion-e603e9
- **Agente emisor**: Claude Code
- **Agente receptor**: Claude Code
- **Estado**: implementación
- **Fase completada**: base, historia 1 (SC-002 parcial), historia 2 (SC-003 parcial) y de la historia 3 T034–T039; queda T040 (APK de Cordova y reloj sin compilar)
- **Siguiente tarea autorizada**: T041
- **Commit base**: 839a558
- **Aprobaciones**: spec y plan aprobados por el propietario (registro de la spec)
- **Comprobaciones**: 167 pruebas de `backend/tests`, 7 del cliente HTTP y 7 de `frontend/tests/test_*.py`; `offline-regression.js` en OK; `android`, `reglas`, `servidor` y `topologia` en OK; app nativa compilada con datos inventados (versión 16), sin instalar. `docs` con el desfase conocido hasta T048 y `git` (también dentro de `specs`) por el `core.hooksPath` del worktree. Sin ejecutar: la app en un dispositivo, APK de Cordova, reloj, Garmin real, base y datos reales, Supabase y CI en GitHub
- **Bloqueos**: ninguno
- **Fecha**: 2026-12-08

## Instrucciones al agente receptor

- Seguir por T041 y marcar `[X]` solo lo verificado. El camino nuevo se activa con `GARMIN_LEGACY_DASHBOARD=0`.
- Leer `implementation-decisions.md` antes de crear código; sus decisiones son normativas.
- La rama está abierta en el worktree de la copia oficial; la carpeta principal quedó en `main`.
- La API nueva usa el puerto 5182, el mismo que `notas_local.py`: no arrancar las dos a la vez.
- No leer ni versionar `.env`, `.garmin_tokens`, `data/`, `dashboard.html`, logs ni datos reales. No sincronizar Garmin.
- No hacer push, PR, merge, etiqueta ni despliegue sin el «pásalo» del propietario.
- En el frontend conectado el pie dice «leídos de la API local» (antes, el nombre de la base). La web de siempre sigue siendo la predeterminada: preguntar al propietario antes de cambiarlo.
