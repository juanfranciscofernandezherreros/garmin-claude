# Quickstart de validacion

Guia para la futura implementacion. No usa `.env`, `.garmin_tokens`, `data/` ni servicios reales.

## Prerrequisitos

Windows 11, PowerShell, Python 3.14 en `.venv`, Node 22, dependencias fijadas y fixtures sanitizados. Para integracion, una base PostgreSQL aislada sin datos personales.

## Validacion estatica

```powershell
.\.venv\Scripts\python.exe comprobar.py git
.\.venv\Scripts\python.exe comprobar.py specs
.\.venv\Scripts\python.exe comprobar.py reglas
git diff --check
```

Esperado: rama correcta, hooks activos y comprobaciones en OK. El desfase conocido de `docs/ingenieria-inversa.html` debera resolverse o quedar documentado antes del cierre.

## Backend y contrato

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests -q
.\.venv\Scripts\python.exe comprobar.py servidor
.\.venv\Scripts\python.exe comprobar.py ci
```

Con el servidor de pruebas levantado, probar `/api/v1/health`, `/api/v1/dashboard`, notas, comidas, plan y sync simulado. Comprobar exitos, errores `400/403/404/409/422/503`, OpenAPI y ausencia de secretos.

## Regresion de presentacion y snapshots

```powershell
.\.venv\Scripts\python.exe build_dashboard.py
.\.venv\Scripts\python.exe comprobar.py coherencia
.\.venv\Scripts\python.exe comprobar.py dashboard
.\.venv\Scripts\python.exe comprobar.py navegador
.\.venv\Scripts\python.exe comprobar.py apk
.\.venv\Scripts\python.exe comprobar.py android
.\.venv\Scripts\python.exe comprobar.py connectiq
```

Comparar la salida nueva con fixtures de referencia en las diez pestanas, escritorio, 375 px, claro y oscuro. No sincronizar Garmin.

## Rollback

Detener tras cada fase, reactivar la fachada anterior y repetir servidor, dashboard y navegador. El rollback solo es valido si no modifica plan ni datos y las rutas antiguas siguen respondiendo.
