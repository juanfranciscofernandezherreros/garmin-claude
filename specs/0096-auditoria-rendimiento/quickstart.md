# Guía de ejecución — 0096

Solo datos inventados y una base desechable. No ejecutar nada contra el dashboard ni la base del usuario: el propio harness lo impide.

## Preparar (una vez, fuera de la medición)

- `.venv` del proyecto, Node 24 o posterior, binarios de PostgreSQL (`C:\PostgreSQL\19\bin`, `PG_BIN` o el `PATH`) y Edge.
- Dependencias de la web: `npm --prefix frontend ci`.
- Cerrar el dashboard: la medición del arranque y la web conectada usan los puertos 5180 y 5182, y si están ocupados no miden.
- Desde la raíz del proyecto, en PowerShell:

```powershell
$env:PYTHONPATH = "$PWD;$PWD\backend"
```

## Comprobar la infraestructura

```powershell
.\.venv\Scripts\python.exe -m unittest backend.tests.performance.auditoria.test_aislamiento backend.tests.performance.auditoria.test_fixtures backend.tests.performance.auditoria.test_medidas backend.tests.performance.auditoria.test_arranque backend.tests.performance.auditoria.test_sql backend.tests.performance.auditoria.test_cache backend.tests.performance.auditoria.test_web backend.tests.performance.auditoria.test_sincronizacion
```

```powershell
.\.venv\Scripts\python.exe -m backend.tests.performance.auditoria --perfil smoke
```

`smoke` no mide rendimiento.

## Medir

Cada capa escribe un JSON en la carpeta de `--salida`. Opciones: `--capa` (se puede repetir), `--tamano`, `--semilla`, `--repeticiones`. Salida 0 bien, 1 alguna medición con fallos, 2 argumentos no válidos.

| Escenario | Orden (tras `.\.venv\Scripts\python.exe -m backend.tests.performance.auditoria`) | Duración aproximada | Fichero |
|---|---|---|---|
| Arranque en frío y reapertura (500 actividades, n=5) | `--perfil base --capa arranque --salida <carpeta>` | 1–2 min | `arranque.json` |
| API por dentro y por HTTP, caché, escrituras, base vacía y apagada | `--perfil base --capa api --salida <carpeta>` | 4–5 min | `backend.json` |
| Consultas SQL y planes | `--perfil base --capa sql --salida <carpeta>` | 1 min | `sql.json` |
| Fases internas, conexión y cProfile (diagnóstico) | `--perfil base --capa perfiles --salida <carpeta>` | 1–2 min | `perfiles.json` |
| Web: 10 pestañas × 3 tamaños × 2 temas, con fixtures y conectada; móvil con CPU ×4 (n=10) | `--perfil base --capa web --salida <carpeta>` | 30–45 min | `frontend-fixtures.json`, `frontend-conectado.json` |
| Sincronización con un Garmin falso, con y sin las pausas | `--perfil base --capa sync --salida <carpeta>` | 6–7 min | `sync.json` |
| De 100 a 20000 actividades: API, SQL y web (los tamaños que no caben en memoria quedan anotados) | `--perfil completo --capa escala --salida <carpeta>` | 6–10 min | `escala.json` |

Antes de comparar dos ejecuciones, mirar `entorno.ram_libre_bytes` y `entorno.cpu_ocupada_pct_al_empezar`: con otros programas trabajando, las diferencias pequeñas no significan nada.
