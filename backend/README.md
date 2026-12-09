# Backend de garmin-claude (specs 0089 y 0091)

Todo el producto Python: la API local `/api/v1/`, los cálculos, la base y las órdenes (`app/cli/`).

## Arranque local

Para usar el dashboard, `Abrir dashboard.bat` (`app/cli/servidor_local.py`: API en 5182 y página en 5180). Solo la API:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 5182
```

- Solo escucha en `127.0.0.1`. Health y Swagger: `http://127.0.0.1:5182/api/v1/health` y `/api/v1/docs`.
- Requiere `GARMIN_DB_URL` en `.env`, con el PostgreSQL local (spec 0091). No hay base remota ni de reserva, y su contenido no se muestra.
- Esquema y migraciones: `db/` (ver su README).
- Dependencias: instalar con `requirements.lock` (versiones y hashes fijados). No hay instalación global.

## Privacidad

- Ningún dato personal, cadena de conexión, token de Garmin ni payload va a logs, errores ni fixtures.
- Las rutas `/api/v1/*` exigen host loopback, `X-Notas: 1` y `Origin` permitido si existe.
- El usuario sale solo de la configuración (`GARMIN_USUARIO`); nunca de la petición.

## Frontera entre capas

`api → services → domain/ports`. Los repositorios y las integraciones implementan los puertos. `domain` no importa FastAPI, SQL ni Garmin, y el backend no importa nada de `frontend/`, `ui/`, nada de aplicaciones móviles (retiradas en la spec 0095).

## Pruebas

- `tests/fixtures/`: datos sintéticos (ver su README).
- `tests/unit`, `tests/integration`, `tests/contract` y `tests/performance`, con `tests/golden/` (equivalencia con `ui/*.js`).
- Ejecutar desde `backend/`, con la raíz y `backend/` en `PYTHONPATH`: `python -m unittest discover -s tests -t .`
