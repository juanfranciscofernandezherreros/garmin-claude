# Handoff de la spec 0089

- **Spec**: 0089-separacion-backend-frontend
- **Rama**: refactor/0089-separacion-backend-frontend
- **Copia oficial**: C:\Develop\garmin-claude\.claude\worktrees\t015-continuacion-e603e9
- **Agente emisor**: Claude Code
- **Agente receptor**: Claude Code
- **Estado**: implementación
- **Fase completada**: base (T001–T012) y, de la historia 1, T013–T018 y T022
- **Siguiente tarea autorizada**: T019, solo tras decidir el bloqueo
- **Commit base**: a194063
- **Aprobaciones**: spec y plan aprobados por el propietario (registro de la spec)
- **Comprobaciones**: 124 pruebas de `backend/tests` y 7 de `frontend/tests/http-client.test.js` en OK; `specs`, `reglas` y `topologia` en OK. `docs` con el desfase conocido hasta T048. `git` falla solo porque el worktree impone `core.hooksPath` absoluto (el propietario autorizó seguir). Sin ejecutar: navegador, `build_dashboard.py`, apps y CI
- **Bloqueos**: T019–T021 pendientes de una decisión del propietario (ver abajo)
- **Fecha**: 2026-12-08

## Instrucciones al agente receptor

- No empezar T019–T021 sin esa decisión; marcar `[X]` solo lo verificado. T025–T033 dependen solo de la base y no están bloqueadas.
- Leer `implementation-decisions.md` antes de crear código; sus decisiones son normativas.
- La rama está abierta en el worktree de la copia oficial; la carpeta principal quedó en `main`.
- La API nueva usa el puerto 5182, el mismo que `notas_local.py`: no arrancar las dos a la vez hasta T021.
- No leer ni versionar `.env`, `.garmin_tokens`, `data/`, `dashboard.html`, logs ni datos reales. No sincronizar Garmin.
- No hacer push, PR, merge, etiqueta ni despliegue sin el «pásalo» del propietario.

## Bloqueo de T019–T021

T020 pide pintar `DashboardResponse` sin cálculos de negocio (`implementation-decisions.md` §6, FR-007), pero §5 fija que la respuesta solo lleva `D`, `X` y `PL`, sin datos nuevos. La plantilla actual de `build_dashboard.py` llama en el navegador a funciones de `ui/*.js` que calculan plan, agenda, forma, recuperación, nutrición, peso y actividad, también al cambiar filtros o comparar. Con las diez pestañas iguales (FR-010) no se cumplen las dos cosas a la vez. Según el encabezado de ese documento, primero se actualizan spec, plan y tareas, con aprobación.

Opciones:

- **A, por fases (recomendada)**: el frontend nuevo conserva de forma transitoria los cálculos de `ui/*.js`, y se añade una tarea posterior que los sustituye por la API. FR-007 no se cumple hasta esa tarea y la spec no se cierra sin ella.
- **B, primero la API**: se amplía el contrato con las vistas ya calculadas y las consultas de filtros y comparación antes de mover la plantilla. Es más trabajo y hay más riesgo de que la página cambie.
