# Verificación por tarea — 0096

Registro de lo realmente ejecutado. Sin rutas privadas, secretos ni datos personales. El intérprete es el `.venv` del proyecto.

## T001 — Recepción (2026-12-10, Claude Code)

Commit de partida: `c72a53c` (rama `chore/0096-auditoria-rendimiento`, 7 commits sobre `origin/main` en `3d083df`).

| Comprobación | Resultado |
|---|---|
| `git status` / rama | Limpia; `chore/0096-auditoria-rendimiento`. |
| Aprobaciones | Spec y plan aprobados por el propietario el 2026-12-10 (registro de `spec.md` y estado de `plan.md`). |
| `core.hooksPath` | Valía la ruta absoluta de los hooks de la carpeta principal (configuración de la copia de trabajo). Con permiso expreso del propietario: `git config --worktree core.hooksPath .githooks`. |
| Hooks | `.githooks/{pre-commit,commit-msg,pre-push}` presentes e idénticos a los de la carpeta principal. |
| `comprobar.py git` | OK (antes de la corrección: 1 error por `core.hooksPath`). |
| Spec Kit: `check-prerequisites.ps1 -Json -RequireTasks -IncludeTasks` con `SPECIFY_FEATURE_DIRECTORY` | Reconoce la carpeta 0096 con `research.md`, `data-model.md`, `quickstart.md` y `tasks.md`. No recrea rama ni documentos. |
| `comprobar.py specs` | specs y reglas OK; `docs` con 1 error (HTML sin regenerar), que se resuelve en T038. |
| Coherencia documental | 42 tareas; FR-001–FR-014 y SC-001–SC-008 citados en `tasks.md`. No se ha lanzado `/speckit-analyze`: vale el análisis estático de `analysis.md` más este recuento. |
| Handoff | No existe `handoff.md`: la planificación se hizo en remoto y el propietario encarga la implementación en el chat. `comprobar.py transferencia` no aplica. |

Entorno observado: Node 26 (el plan citaba Node 24; `package.json` pide `>=24`) y PostgreSQL 19.0.

## T002 — Inventario (2026-12-10)

23 operaciones de `docs/openapi-v1.json` y las 10 pestañas de `tabs.ts`, volcadas en `research.md` («Inventario verificado»). Sin discrepancias con la matriz M1. Sin acceso a datos.

## T003 — Metodología (2026-12-10)

`evidencias/metodologia.md`: cada escenario tiene unidad, muestra, método, condición de fin y timeout. No cambia el alcance ni el plan aprobados.

## T004 y T005 — Guardas y base desechable (2026-12-10)

Comando: `.\.venv\Scripts\python.exe -B -m unittest backend.tests.performance.auditoria.test_aislamiento` (con `PYTHONPATH` = raíz y `backend`). Resultado: 11 pruebas, OK.

Cubren: cadena ausente, host externo, puerto 5432 y del dashboard, otro puerto u otra base; puerto ocupado; entorno sin cadenas ni tokens heredados; bloqueo de `.env`, `.garmin_tokens`, `data/`, red externa y puerto 5432; sin programas no arranca nada; fallo de arranque sin conexión y con limpieza; instancia real con marca comprobada, marca ajena rechazada y carpeta y puerto liberados, también tras una excepción.

Límite: el vigilante es el gancho de auditoría de Python y cubre los procesos Python del harness; el navegador se restringe aparte (T020).

## T006 y T007 — Datos sintéticos (2026-12-10)

`unittest backend.tests.performance.auditoria.test_fixtures`: 5 pruebas, OK (determinismo por semilla y fecha, cardinalidades, coherencia, carga repetible, aislamiento del otro usuario, plan válido, base vacía con el error previsto).

Los cinco tamaños se han preparado en una instancia desechable; manifiestos con hash y filas por tabla en `evidencias/fixtures-manifiesto.json`. Limitación: las series diarias tienen una muestra cada 15 minutos, menos densas que las de un reloj real, y el detalle de cada actividad lleva 300 puntos de tres métricas.

## T008 y T009 — Estadística y formato (2026-12-10)

`unittest backend.tests.performance.auditoria.test_medidas`: 11 pruebas, OK (percentiles conocidos, sin p95 con menos de 20 muestras ni p99 con menos de 200, fallos y *timeouts* aparte, valores imposibles rechazados, no disponible ≠ 0, sin cadenas ni rutas ni nombres del equipo en las evidencias, comparación solo entre condiciones iguales). Memoria (RSS) por la API de Windows; fuera de Windows queda como no disponible.

## T010 — Orden de la auditoría (2026-12-10)

`python -m backend.tests.performance.auditoria`: `--help` → 0; `--perfil smoke` → 0 (100 actividades en instancia propia, limpiada); perfil no válido → 2; capa sin implementar → 2 sin medir; fallo provocado en la instancia → 1.
