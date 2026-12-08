# Handoff de la spec 0089

- **Spec**: 0089-separacion-backend-frontend
- **Rama**: refactor/0089-separacion-backend-frontend
- **Copia oficial**: C:\Develop\garmin-claude\.claude\worktrees\t015-continuacion-e603e9
- **Agente emisor**: Claude Code
- **Agente receptor**: Codex
- **Estado**: verificación
- **Fase completada**: T001–T058 (T040 y T043 en los pendientes P11 y P12); spec cerrada
- **Siguiente tarea autorizada**: verificación corta del commit de cierre
- **Commit base**: 411b2153a854ae1700888be24e5c81f102c4aee1
- **Aprobaciones**: spec y plan aprobados por el propietario (registro de la spec)
- **Comprobaciones**: ver «Estado de las comprobaciones»
- **Bloqueos**: ninguno
- **Fecha**: 2026-12-08

## Verificación corta del cierre

- Solo lectura; se escribe únicamente `audit.md`, actualizado con `Commit auditado: 411b2153a854ae1700888be24e5c81f102c4aee1` y `Commit anterior: 743d6b1378fdf81a7658f851b84036606fc3b074`.
- Diff: `git diff 743d6b1..411b2153a854ae1700888be24e5c81f102c4aee1`. Son el informe, el cierre (estado, registro, T055, P9), criterios, `CHANGELOG.md`, `specs/README.md`, la página de ingeniería inversa y este handoff: sin código.
- Comprobar que el cierre no da por hecho nada sin ejecutar y que P8–P13 siguen declarados.
- Repetir `comprobar.py ci` y `node frontend/tests/offline-regression.js` y anotar el resultado propio en la tabla (A-002 y la fila `ci`).
- `comprobar.py transferencia` dará **un error esperado**: la spec está «cerrada» y el validador pide «aprobada» o «en curso».
- Después, `comprobar.py auditoria specs/0089-separacion-backend-frontend/audit.md` debe salir con 0.
- Mismos límites: sin `.env`, `.garmin_tokens`, `data/` ni datos reales; sin Garmin ni Supabase; sin cambiar de rama, subir ni mezclar.

## Comprobaciones de Claude Code en el cierre

- `comprobar.py ci`: 18 de 18 obligatorias en OK. Regresión sin conexión en OK.

## La primera verificación corta quedó bloqueada: entorno

`audit.md` salió «BLOQUEADA» porque `comprobar.py ci` no terminó en la sesión de Codex. No se ha cambiado ningún código.

**Lo comprobado** (PowerShell, 2026-12-08):

- La copia oficial **no tiene `.venv`**: `.\.venv\Scripts\python.exe` no existe aquí y `node frontend/tests/offline-regression.js` sin `PYTHON` falla con `ENOENT`. Hay que usar el intérprete de la carpeta principal.
- La matriz tarda **122 s** (`auditoria` ~40 s, `backend` ~35 s, `transferencia` ~27 s). Un límite de espera de 120 s o menos la corta antes del final, y sin `-u` la salida llega a trozos y parece parada.

La causa exacta en la sesión de Codex no se ha podido reproducir desde Claude Code. No se crea un enlace `.venv` en la copia: borrar la copia de trabajo podría llevarse el entorno de la carpeta principal.

**Cómo ejecutarlo**, dando al menos 10 minutos de espera a la orden de CI:

```powershell
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:PYTHON = "C:\Develop\garmin-claude\.venv\Scripts\python.exe"
& $env:PYTHON -u comprobar.py ci
node frontend/tests/offline-regression.js
```

**Resultados reales de Claude Code** con esas órdenes:

- `comprobar.py ci`: `ci: OK (18/18 obligatorias en OK)`, salida 0. Obligatorias: sintaxis-python, sintaxis-js, specs, reglas, docs, git, comparar, entrenamientos, servidor, coherencia, transferencia, contrato-ci, auditoria, conexion, topologia, backend (196 pruebas), contrato-api y frontend. OMITIDAS (opcionales): regresion, dashboard, plan, navegador, apk, android y connectiq.
- Regresión sin conexión: `offline: OK`, salida 0, 8 s.
- Aviso sin efecto en el resultado: `SyntaxWarning` por una barra invertida en `frontend/tests/test_ensamblar.py:3`.

**Para Codex:** desde `411b215` solo cambian `handoff.md` y `audit.md`, así que el commit auditado sigue siendo el mismo. Anota en `audit.md` solo lo que ejecutes tú; si tu entorno vuelve a cortar la matriz, di en qué comprobación se detuvo. La línea «T055: falta cerrar» del informe está desfasada: T055 está hecha.
