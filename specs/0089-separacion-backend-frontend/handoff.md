# Handoff de la spec 0089

- **Spec**: 0089-separacion-backend-frontend
- **Rama**: refactor/0089-separacion-backend-frontend
- **Copia oficial**: C:\Develop\garmin-claude\.claude\worktrees\t015-continuacion-e603e9
- **Agente emisor**: Claude Code
- **Agente receptor**: Codex
- **Estado**: verificación
- **Fase completada**: T001–T058 salvo T055 (cierre); T040 y T043 sacadas a los pendientes P11 y P12 por el propietario
- **Siguiente tarea autorizada**: auditoría independiente del commit base; T055 después, de Claude Code
- **Commit base**: 743d6b1378fdf81a7658f851b84036606fc3b074
- **Aprobaciones**: spec y plan aprobados por el propietario (registro de la spec)
- **Comprobaciones**: ver «Estado de las comprobaciones»
- **Bloqueos**: ninguno
- **Fecha**: 2026-12-08

## Qué auditar

- Solo lectura. El único fichero que se escribe es `specs/0089-separacion-backend-frontend/audit.md`, con la plantilla de `specs/0086-auditoria-independiente/audit.md`.
- Commit auditado: `743d6b1378fdf81a7658f851b84036606fc3b074`. Diff: `git diff origin/main...743d6b1378fdf81a7658f851b84036606fc3b074`.
- Riesgo propuesto: **crítico** (datos, privacidad, tokens, sincronización con Garmin y escritura en la base); nivel `independiente`.
- Artefactos: `spec.md`, `plan.md`, `tasks.md`, `implementation-decisions.md`, `contracts/`, `data-model.md` y `quickstart.md` de la spec; constitución, `AGENTS.md` y `.claude/rules/`.

Mirar sobre todo:

1. **Privacidad y red:** la API solo en loopback; host, `Origin` y `X-Notas` en todas las rutas, también las de siempre (`backend/app/api/`); ningún payload, texto, token ni cadena de conexión en errores o registros.
2. **Base:** toda lectura y escritura filtra por el usuario configurado; upsert; TLS solo desactivado en loopback (`backend/app/repositories/`).
3. **Sincronización y Garmin:** idempotencia, reintentos, pausas, nada de `--borrar-eliminadas` desde la API ni escrituras en Garmin Connect (`backend/app/services/sync_service.py`, `backend/app/integrations/`).
4. **Equivalencia de cálculos:** `backend/app/domain/calculations/` frente a `ui/*.js` y `coach.py`; la página predeterminada ya pinta los de Python (T058).
5. **Compatibilidad y vuelta atrás:** órdenes de `datos_bd.py`, `plan_bd.py`, `garmin_sync.py`, `garmin_details.py` y `notas_local.py`; `GARMIN_LEGACY_DASHBOARD`.
6. **Lo que se declara y no se cumple:** SC-003, SC-006, SC-007 y SC-010 figuran como parciales en `docs/criterios.md`.

## Estado de las comprobaciones

Con datos inventados, en la copia oficial:

- `backend/tests`: 196 pruebas en OK. `frontend/tests`: 7, y 8 del cliente HTTP, en OK; regresiones conectada y sin conexión en OK.
- `comprobar.py ci`: 17 de 18 obligatorias en OK. `git` en ERROR solo por `core.hooksPath` (pendiente P9); en OK con la ruta relativa.
- Omitidas: `plan` y la generación con datos reales (la copia no tiene `.env`).
- Sin ejecutar: CI en GitHub, dispositivo, APK de Cordova, reloj, Garmin real, base y datos reales y Supabase.

Órdenes, desde la copia oficial (`$py = "C:\Develop\garmin-claude\.venv\Scripts\python.exe"`, `$env:PYTHONDONTWRITEBYTECODE = 1`):

```powershell
& $py comprobar.py transferencia specs/0089-separacion-backend-frontend/handoff.md
& $py comprobar.py ci
$env:PYTHONPATH = "$PWD;$PWD\backend"; Push-Location backend; & $py -m unittest discover -s tests -t .; Pop-Location
node --test frontend/tests/http-client.test.js
$env:PYTHON = $py; node frontend/tests/dashboard-regression.js; node frontend/tests/offline-regression.js
```

Las regresiones necesitan libres los puertos 5180–5182: cerrar antes el dashboard.

## Límites

- No leer ni versionar `.env`, `.garmin_tokens`, `data/`, `dashboard.html`, logs ni datos reales. No sincronizar Garmin ni tocar Supabase.
- No modificar código, cambiar de rama, `reset`, `push`, PR, merge ni etiquetas.

## Después de la auditoría

- Si queda `BLOQUEADA`, corrige Claude Code (como mucho dos veces) y se reaudita el commit nuevo.
- Cerrar la spec (T055) cambia ficheros fuera de `audit.md` y `handoff.md`, así que el informe quedará obsoleto: hará falta una verificación corta del commit de cierre, como en la 0088.
