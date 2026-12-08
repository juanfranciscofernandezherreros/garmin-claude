# Decisiones cerradas de implementacion

Este documento es normativo para la implementacion de la spec 0089. Si una tarea contradice este documento, se detiene la tarea y se actualizan primero spec, plan y tareas. No se permite escoger otra alternativa por conveniencia.

## 1. Procesos y puertos

- Backend API: `127.0.0.1:5182`, arranque con `.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 5182`.
- Frontend estatico: `127.0.0.1:5180`, servido por el adaptador estatico existente o equivalente, sin logica de negocio.
- El navegador abre `http://127.0.0.1:5180/`; Swagger y health viven en `http://127.0.0.1:5182/api/v1/docs` y `/api/v1/health`.
- `notas_local.py` deja de ser servidor de negocio y pasa a ser fachada/orquestador compatible: inicia API y servidor estatico, conserva mensajes y cierra ambos procesos.
- El backend no importa ningun modulo de `frontend/`, `ui/`, Android, Cordova o Connect IQ.
- El frontend solo conoce `GARMIN_API_ORIGIN` o la configuracion equivalente, cuyo valor por defecto es `http://127.0.0.1:5182`.
- CORS solo permite `http://127.0.0.1:5180`, `http://localhost:5180` y peticiones sin `Origin` procedentes de CLI local. No se permite `*`.

## 2. Dependencias y versiones

- Python: 3.14.
- FastAPI: rango compatible `>=0.115,<1`.
- Pydantic: rango `>=2.10,<3`.
- Uvicorn: rango `>=0.30,<1`.
- `pg8000`: se conserva la familia actual y se fija la version instalada/verificada en `backend/requirements.lock`.
- `garminconnect`: se conserva la version actual del proyecto, `0.3.20`, salvo incompatibilidad demostrada con Python 3.14.
- `pydantic`, `pg8000` y `garminconnect` no se duplican en otro fichero de dependencias con versiones diferentes.
- T001 debe generar un lock reproducible con hashes o versiones exactas; CI instala ese lock. No se instala nada globalmente.
- No se añade ORM, cliente Supabase, framework JavaScript, bundler obligatorio, Docker ni microservicio.

## 3. Estructura obligatoria del backend

```text
backend/
  app/
    main.py                 # crea FastAPI y registra routers/middleware
    config/                 # settings y logging
    api/
      router.py             # router raiz /api/v1
      errors.py             # excepciones y respuestas
      security.py           # loopback, host/origin y X-Notas
      v1/                   # dashboard, notas, comidas, plan, sync, health
    domain/
      entities.py           # entidades sin imports HTTP/SQL/Garmin
      calculations/         # calculos deportivos unicos
      ports.py              # interfaces de repositorio/integracion
    schemas/                # Pydantic de entrada/salida
    services/               # casos de uso
    repositories/           # SQL pg8000 y transacciones
    integrations/           # Garmin, snapshots y frontera MCP
```

Regla de dependencias: `api -> services -> domain/ports`; `repositories` e `integrations` implementan puertos; `domain` no importa ninguna capa externa. Los routers no ejecutan SQL ni llamadas Garmin.

## 4. Seguridad local

- Todas las rutas `/api/v1/*` exigen host `127.0.0.1` o `localhost`; el backend sigue escuchando solo en `127.0.0.1`.
- Todas las rutas de datos exigen `X-Notas: 1`. Health y OpenAPI tambien lo exigen para mantener una unica defensa local.
- Se valida `Origin` cuando existe. Se rechazan origenes distintos de los dos frontends locales permitidos.
- No hay login web, cookies, JWT ni credenciales en el frontend.
- El usuario se determina solo con la configuracion existente (`GARMIN_USUARIO` y contexto equivalente); nunca se acepta `user_id` desde JSON, query o path para seleccionar datos.
- Tokens Garmin solo se leen en `integrations/garmin_auth.py`; nunca se devuelven, se registran o se pasan a un router.
- El contenido de notas/comidas, payload Garmin y cadenas de conexion nunca aparecen en logs, errores, fixtures, specs o CI.
- Cada respuesta puede incluir `X-Request-ID` aleatorio, pero ese identificador no contiene datos personales ni se persiste.

## 5. Contrato de respuestas

- `GET /api/v1/health` devuelve `200 {"status":"ok","api_version":"v1"}` sin estado de base ni datos personales; si el proceso no puede atender, devuelve `503` con `ApiError`.
- `GET /api/v1/dashboard` devuelve `DashboardResponse` con exactamente `version`, `generated_at`, `data`, `details`, `plan`, `sync` y `capabilities`. `data`, `details` y `plan` conservan la forma semantica de `api/datos` (`D`, `X`, `PL`) sin datos nuevos.
- `GET /api/v1/notas` y `/comidas` devuelven `{ "items": [...] }` ordenados como hoy. Las mutaciones devuelven el recurso afectado y no escriben su texto en logs.
- `POST` recibe solo campos de creacion; `PATCH` solo campos modificables; campos desconocidos producen `422`.
- `GET/PATCH /api/v1/plan` valida el plan completo antes de escribir. Las modificaciones incluyen `expected_version`; si no coincide, devuelven `409` sin escribir.
- `POST /api/v1/sync` no acepta `--borrar-eliminadas`, tokens, fechas arbitrarias ni comandos. El endpoint usa la politica fija del dashboard y devuelve solo recuentos y estado.
- `ApiError` tiene `{ "code": string, "message": string, "request_id": string|null, "field_errors": object|null }`.
- Codigos: `400` regla de negocio, `403` host/origen/cabecera, `404` id inexistente, `409` version/conflicto, `422` esquema, `503` dependencia y `500` error interno saneado.

### Propuesta T056 (PENDIENTE DE APROBACION; todavia no es normativa)

Rutas y formas en `contracts/api-v1.md`, «Propuesta T056». `DashboardResponse` no cambia. Tres decisiones del propietario, con la opcion recomendada:

1. **Comparar sin conexion.** La pagina suelta y la APK no pueden pedir la comparacion y no es viable precalcular todas las parejas. Recomendado: solo ellas siguen usando `ui/comparar.js` (la web conectada usa la API), como excepcion escrita en FR-007 y §6. Alternativa: quitar Comparar sin conexion, lo que rompe la paridad de FR-011.
2. **Pagina abierta otro dia.** Los resultados quedan calculados en la fecha de generacion. Recomendado: si la fecha del dispositivo es otra, la pagina escribe la fecha en lugar de «hoy» o «anoche», sin recalcular recuperacion, tendencias ni cumplimiento (la app nativa ya los deja como se generaron, aunque conserva «anoche»).
3. **Vuelta atras.** `frontend/src/` monta tambien la pagina predeterminada, que pasara a recibir las vistas calculadas por Python (incrustadas al generar y en `api/datos`). Recomendado: aceptarlo; para estos calculos la vuelta atras deja de ser `GARMIN_LEGACY_DASHBOARD=1` y es la etiqueta anterior (cambia §9). Alternativa: mantener dos paginas, duplicando el frontend.

`ui/*.js` no se borra en T058: la usan todavia `ui/exportar_app.js` y las comprobaciones, hasta la retirada de §9.

## 6. Fuente unica de calculos

- `backend/app/domain/calculations/` es la unica implementacion autorizada para calculos de plan, agenda, forma, recuperacion, nutricion, peso, actividad y resumen.
- `frontend/` solo transforma datos para componentes y formato visual; no calcula kilometros, objetivos, fases, cargas, nutricion ni predicciones.
- Kotlin y Monkey C solo deserializan y pintan snapshots; no recalculan plan ni metricas.
- Durante la migracion se conservan copias antiguas solo para comparar fixtures. Se eliminan despues de dos ciclos completos de equivalencia y rollback probado.
- Transitorio (traslado por fases): hasta completar T056-T058, el frontend web puede llamar a los calculos existentes de `ui/*.js`. No se copian dentro de `frontend/` (el generador o el servidor estatico los toma de `ui/`), no se modifican para el frontend nuevo y no se añade ningun calculo en JavaScript. La respuesta de §5 no cambia en este paso.

## 7. Offline y snapshots

- La web siempre necesita API; si no responde muestra error y no inventa datos.
- Cordova y Android usan `OfflineSnapshot` generado en `frontend/dist`/artefactos ignorados; pueden leerlo sin red, pero no mutarlo ni sincronizar.
- Connect IQ usa `WatchSnapshot` reducido, sin nulos, sin permisos de red y con los limites actuales de memoria.
- Snapshots no se versionan si contienen datos reales. Las pruebas usan fixtures.
- Cada snapshot incluye `version`; una version incompatible muestra mensaje de regeneracion y no intenta interpretar campos desconocidos.

## 8. Persistencia y conflictos

- Se mantiene el esquema `garmin`; no hay migracion SQL en esta spec.
- Repositorios usan `pg8000`, parametros y transacciones explicitas; toda consulta filtra `ContextoUsuario.user_id`.
- Plan: control optimista por `expected_version`, `409` ante conflicto y cero escritura parcial.
- Notas/comidas: transaccion por operacion; ultimo cambio valido gana, salvo id inexistente (`404`).
- Sincronizacion: cerrojo de proceso; una segunda solicitud responde `409` mientras haya una en curso. Los datos validos previos se conservan ante fallos parciales.

## 9. Migracion y rollback

1. Caracterizar: fixtures y salidas actuales; no cambia el usuario.
2. Paralelo: backend nuevo lee y calcula, fachada antigua sigue atendiendo.
3. Dashboard: frontend en 5180 contra API en 5182; se conserva camino antiguo con interruptor local `GARMIN_LEGACY_DASHBOARD=1`.
4. Escrituras: notas, comidas y plan delegan en servicios nuevos; CLI anterior sigue siendo fachada.
5. Offline: snapshots nuevos alimentan Cordova/Android/Connect IQ; comprobar paridad.
6. Retirada: eliminar duplicidades y rutas solo despues de dos ciclos equivalentes, pruebas verdes y aprobacion.

Rollback de cada fase: activar `GARMIN_LEGACY_DASHBOARD=1`, detener procesos nuevos, abrir la fachada anterior y repetir servidor/dashboard/navegador. No se usa `reset`, no se borran datos y no se sincroniza Garmin durante rollback.

## 10. CI y observabilidad

- CI ejecuta sintaxis, unitarias, integracion con dobles, contratos, arquitectura, `comprobar.py ci`, dashboard, docs y reglas sin secretos.
- Las pruebas que necesiten PostgreSQL usan servicio efimero o fixture aislado; las que necesiten Supabase real se omiten en CI con motivo y se ejecutan manualmente sin datos personales.
- Logs: inicio/fin, duracion, estado y recuentos agregados; nunca payloads, textos, URLs completas ni excepciones de conexion.
- No se añade sistema externo de metricas/tracing; basta logging estructurado y `X-Request-ID` hasta una futura spec.
- Objetivo de rendimiento: `GET /api/v1/health` <100 ms y `GET /api/v1/dashboard` <2 s en entorno local de referencia, medido con fixtures; una regresion >20 % bloquea la retirada.

## 11. Criterio de terminado de cada fase

Una fase solo se marca completa si sus pruebas independientes pasan, el rollback se ha probado, no hay secretos en diff, se actualizan docs afectadas y se crea un commit Conventional Commit. Si una prueba no puede ejecutarse, queda `OMITIDA` con motivo y la fase no se considera plenamente verificada.
