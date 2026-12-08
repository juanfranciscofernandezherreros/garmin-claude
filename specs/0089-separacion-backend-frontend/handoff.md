# Handoff de la spec 0089

- **Spec**: 0089-separacion-backend-frontend
- **Rama**: refactor/0089-separacion-backend-frontend
- **Copia oficial**: C:\Develop\garmin-claude\.claude\worktrees\t015-continuacion-e603e9
- **Agente emisor**: Claude Code
- **Agente receptor**: Claude Code
- **Estado**: cierre
- **Fase completada**: spec cerrada; T040 y T043 sacadas a pendientes por el propietario
- **Siguiente tarea autorizada**: ninguna
- **Commit base**: ff6d5c5
- **Aprobaciones**: spec y plan aprobados por el propietario (registro de la spec)
- **Comprobaciones**: con datos inventados: 196 pruebas de `backend/tests`, 7 de `frontend/tests`, 8 del cliente HTTP, regresiones conectada y sin conexión, vuelta atrás, `comprobar.py ci` y `git` (este con `core.hooksPath` relativo solo para la ejecución). Sin ejecutar: auditoría independiente, CI en GitHub, dispositivo, APK de Cordova, reloj, Garmin real, base y datos reales y Supabase
- **Bloqueos**: ninguno
- **Fecha**: 2026-12-08

## Instrucciones al agente receptor

- Quedan los pendientes P11 a P13 de `spec.md`. El cambio toca datos, privacidad y sincronización: riesgo crítico según la spec 0086, auditoría independiente antes de integrar.
- Desde T058 la página predeterminada pinta las vistas calculadas por Python (`build_dashboard.vistas_pagina`); la vuelta atrás de esos cálculos es la etiqueta anterior. El camino nuevo de datos sigue activándose con `GARMIN_LEGACY_DASHBOARD=0`.
- Antes del «pásalo», medir con datos reales (T054) el tiempo y el tamaño de la página: ahora lleva las vistas.
- Leer `implementation-decisions.md` antes de crear código; sus decisiones son normativas.
- La rama está abierta en el worktree de la copia oficial; la carpeta principal quedó en `main`.
- La API nueva usa el puerto 5182, el mismo que `notas_local.py`: no arrancar las dos a la vez.
- No leer ni versionar `.env`, `.garmin_tokens`, `data/`, `dashboard.html`, logs ni datos reales. No sincronizar Garmin.
- No hacer push, PR, merge, etiqueta ni despliegue sin el «pásalo» del propietario.
- En el frontend conectado el pie dice «leídos de la API local» (antes, el nombre de la base). La web de siempre sigue siendo la predeterminada: preguntar al propietario antes de cambiarlo.
