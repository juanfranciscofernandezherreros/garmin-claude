# Backend de garmin-claude (spec 0089)

API local que lee y escribe los datos del panel, calcula todo lo deportivo y sirve el frontend a través de `/api/v1/`.

## Arranque local

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 5182
```

- Solo escucha en `127.0.0.1`. Health y Swagger: `http://127.0.0.1:5182/api/v1/health` y `/api/v1/docs`.
- Requiere `.env` con la base elegida (`GARMIN_DB_URL` o `SUPABASE_DB_URL`, spec 0088). No se lee ni se muestra su contenido.
- Dependencias: instalar con `requirements.lock` (versiones y hashes fijados). No hay instalación global.

## Privacidad

- Ningún dato personal, cadena de conexión, token de Garmin ni payload va a logs, errores ni fixtures.
- Las rutas `/api/v1/*` exigen host loopback, `X-Notas: 1` y `Origin` permitido si existe.
- El usuario sale solo de la configuración (`GARMIN_USUARIO`); nunca de la petición.

## Frontera entre capas

`api → services → domain/ports`. Los repositorios y las integraciones implementan los puertos. `domain` no importa FastAPI, SQL ni Garmin, y el backend no importa nada de `frontend/`, `ui/`, Android, Cordova ni Connect IQ.

## Pruebas

- `tests/fixtures/`: datos sintéticos (ver su README).
- `tests/unit`, `tests/integration`, `tests/contract` y `tests/performance`, con `tests/golden/` (equivalencia con `ui/*.js`).
- Ejecutar desde `backend/`, con la raíz y `backend/` en `PYTHONPATH`: `python -m unittest discover -s tests -t .`
