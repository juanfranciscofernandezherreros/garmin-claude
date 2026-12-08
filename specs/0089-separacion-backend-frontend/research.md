# Investigacion de la separacion backend/frontend

**Fecha**: 2026-12-08

## Estado actual auditado

- `notas_local.py` concentra HTTP manual, proteccion local, cache, lectura del dashboard, notas, comidas y lanzamiento de sincronizacion.
- `datos_bd.py` y `plan_bd.py` son las puertas actuales a PostgreSQL/Supabase mediante `pg8000`, con seleccion de usuario, upserts, historial y filtros.
- `garmin_sync.py` y `garmin_details.py` contienen sincronizacion incremental, pausas, tolerancia a fallos y detalles; `garmin_login.py` gestiona tokens interactivos.
- `datos_dashboard.py`, `coach.py`, `build_dashboard.py`, `ui/*.js` y Kotlin comparten o duplican calculos y presentacion.
- Cordova usa el HTML generado; Android usa `datos.json`; Connect IQ usa JSON reducido y no tiene red.
- `docs/openapi.json` es manual; `comprobar.py` y `.github/workflows/ci.yml` son puertas de calidad.

## Decision: FastAPI, Pydantic v2 y Uvicorn

**Razon**: satisfacen la API REST versionada, validacion y OpenAPI generado. Permiten probar rutas aisladas y mantener la composicion fuera del dominio.

**Alternativas**: conservar `http.server` no resuelve la separacion; Flask no es la tecnologia solicitada; una API externa o microservicio amplia el despliegue local.

## Decision: repositorios SQL con pg8000, sin ORM

**Razon**: reutiliza la unica puerta existente, evita duplicar el esquema `garmin` y mantiene PostgreSQL local/Supabase.

**Alternativas**: un ORM nuevo duplicaria el modelo; un cliente Supabase directo romperia el acceso PostgreSQL/RLS actual; migrar el esquema esta fuera de alcance.

## Decision: version nueva y compatibilidad temporal

`/api/v1/` sera el contrato nuevo. Las rutas `/api/*` delegaran temporalmente en los mismos casos de uso para no romper navegador, Swagger ni scripts.

## Decision: backend como fuente de calculos conectados

El backend devolvera agregados y snapshots derivados. Frontend, Kotlin y Monkey C renderizaran sin redefinir el plan. Durante la transicion se comparara con los calculos actuales antes de borrar copias.

## Decision: snapshots offline

Cordova, Android y Connect IQ recibiran snapshots versionados sin acceder a PostgreSQL, Supabase, Garmin o la red. No seran una nueva fuente de verdad.

## Decision: seguridad local por capas

Se mantienen loopback, host/origen, limites de payload, cabecera de compatibilidad, errores sin secretos, filtrado por usuario, TLS fuera de loopback y tokens solo en integracion.

No quedan decisiones bloqueantes para planificar. Versiones fijadas y nombres finales se concretaran en tareas sin cambiar estas fronteras.
