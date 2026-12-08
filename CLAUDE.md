# garmin-claude

Panel personal de entrenamiento: descarga Garmin Connect, guarda en un PostgreSQL local y genera un dashboard
(web, APK y app nativa) para preparar la Media Maratón de Madrid del 4 de abril de 2027.

## Stack
- Todo el producto Python está en `backend/` (spec 0091; Python 3.14 del `.venv`, nunca el global): API `/api/v1/`,
  cálculos, servicios, repositorios (`pg8000`, esquema `garmin`, upsert, RLS) y las órdenes en `backend/app/cli/`
  (`garmin_sync.py`, `garmin_details.py`, `garmin_login.py`, `datos.py`, `plan.py`, `generar_dashboard.py`,
  `servidor_local.py`, `dashboard_al_dia.py`). Esquema y migraciones en `backend/db/`.
- Única base: el PostgreSQL local, `GARMIN_DB_URL` en `.env`; solo loopback, sin base remota ni de reserva.
- `frontend/`: web en React/TypeScript que solo pinta (spec 0093); `montaje.py` monta `frontend/dist/` y el HTML
  con los datos dentro (necesita Node); `ui/*.js` queda para la app nativa y las comprobaciones. `comprobar.py topologia` y `contrato` lo vigilan.
- Dashboard local: API en 127.0.0.1:5182 y página en 127.0.0.1:5180.
- `apk/` (Cordova), `android/` (Kotlin + Compose, paridad en `android/paridad.json`),
  `connectiq/` (Monkey C, Forerunner 255).
- Plan de entrenamiento en la base, no en el código; el objetivo sale de `textos.objetivo`.
- Proceso con Spec Kit 1.4.6 (desde la 0077) y política de Git en `.claude/rules/git.md` (0078).
- La política de Git se cumple sola (0080): extensión `git` de Spec Kit, bloqueo en `.claude/settings.json`,
  hooks en `.githooks/` (`core.hooksPath`) y `comprobar.py git`. Nunca `--no-verify` sin permiso.
- Dos agentes (0082): Codex analiza y planifica, Claude Code **implementa y verifica**. Contrato común,
  roles y transferencia en `AGENTS.md`; antes de implementar o reanudar, valida el handoff con `comprobar.py transferencia` cuando exista,
  spec `aprobada` o `en curso` con la spec y el plan aprobados en su registro.
  Sin Codex, Claude hace el flujo completo como siempre.

## Arrancar y probar
- Abrir: `Abrir dashboard.bat`. Sincronizar y regenerar todo: `Actualizar dashboard.bat`.
- Regenerar sin sincronizar: `.\.venv\Scripts\python.exe backend\app\cli\generar_dashboard.py`
  (plan, coherencia, dashboard, navegador y servidor en OK).
- Comprobaciones: `.\.venv\Scripts\python.exe comprobar.py specs` (specs, reglas y docs).
- Verificar en el navegador, en escritorio y a 375 px, sin errores de consola.

## Convenciones
- Todo en español, también resúmenes y cierres; nombres del código tal como están.
- Cada cambio: rama → spec → plan → tareas → commits → «pásalo» (`git.md`, `sdd.md`).
- Nada en Garmin Connect sin confirmación (`--ejecutar`). Ni datos de salud ni `.env` en git.
- Cada cambio se documenta en `ARQUITECTURA.md`, `CHANGELOG.md` y `docs/criterios.md`.
- Reglas por tema en `.claude/rules/`.

Las reglas de producto viven en .specify/memory/constitution.md, el contrato común de los agentes en AGENTS.md
y el estado del producto en specs/README.md
