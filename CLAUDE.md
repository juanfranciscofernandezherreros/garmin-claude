# garmin-claude

Panel personal de entrenamiento: descarga Garmin Connect, guarda en Supabase y genera un dashboard
(web, APK y app nativa) para preparar la Media Maratón de Madrid del 4 de abril de 2027.

## Stack
- Python 3.14 en `.venv` (nunca el global): `garmin_sync.py`/`garmin_details.py` (descarga),
  `datos_bd.py` y `plan_bd.py` (las órdenes de la base; desde la 0089 el SQL está en `backend/app/repositories/`,
  la sincronización en `backend/app/services/` y esos scripts delegan; esquema `garmin`, `pg8000`, upsert, RLS).
  La base la elige `.env` (spec 0088): `GARMIN_DB_URL` (PostgreSQL 19 local o Supabase) o, si no está,
  `SUPABASE_DB_URL`. Sin TLS solo en loopback.
- `build_dashboard.py` + `datos_dashboard.py` + `coach.py`: un solo HTML sin recursos externos.
- Spec 0089: cálculos y API en `backend/`, página en `frontend/` (solo pinta); `ui/*.js` queda para
  la app nativa y las comprobaciones. `comprobar.py topologia` y `contrato` lo vigilan.
- `notas_local.py`: programa local en 127.0.0.1:5182 (dashboard al día, notas, comidas, sincronizar).
- `apk/` (Cordova), `android/` (Kotlin + Compose, paridad en `android/paridad.json`),
  `connectiq/` (Monkey C, Forerunner 255).
- Plan de entrenamiento en Supabase, no en el código; el objetivo sale de `textos.objetivo`.
- Proceso con Spec Kit 1.4.6 (desde la 0077) y política de Git en `.claude/rules/git.md` (0078).
- La política de Git se cumple sola (0080): extensión `git` de Spec Kit, bloqueo en `.claude/settings.json`,
  hooks en `.githooks/` (`core.hooksPath`) y `comprobar.py git`. Nunca `--no-verify` sin permiso.
- Dos agentes (0082): Codex analiza y planifica, Claude Code **implementa y verifica**. Contrato común,
  roles y transferencia en `AGENTS.md`; antes de implementar o reanudar, valida el handoff con `comprobar.py transferencia` cuando exista,
  spec `aprobada` o `en curso` con la spec y el plan aprobados en su registro.
  Sin Codex, Claude hace el flujo completo como siempre.

## Arrancar y probar
- Abrir: `Abrir dashboard.bat`. Sincronizar y regenerar todo: `Actualizar dashboard.bat`.
- Regenerar sin sincronizar: `.\.venv\Scripts\python.exe build_dashboard.py`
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
