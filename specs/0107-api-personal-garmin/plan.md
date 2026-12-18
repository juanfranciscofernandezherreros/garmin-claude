# Plan de implementación: Sincronización del propietario con la API personal de Garmin

**Carpeta**: `specs/0107-api-personal-garmin/` | **Fecha**: 2026-12-18 | **Spec**: [spec.md](spec.md)

**Entrada**: la especificación `specs/0107-api-personal-garmin/spec.md` (aprobada el 2026-12-18)

## Resumen

Un cliente nuevo, `backend/app/integrations/garmin_personal.py`, cambia la clave personal por un token de 24 h y lee la
API personal de Garmin con los mismos nombres de método que `garminconnect` usa hoy en `sync_service.py`. Un cliente
mixto (`ClienteMixto`) envía cada método a la API personal si la cubre y al cliente actual si no; el cliente actual se
abre solo cuando se le pide algo y, si no se puede abrir, sus apartados se saltan y se listan. `garmin_sync.py`,
`garmin_details.py` y `sync_nube.py` construyen el cliente mixto cuando hay clave; sin clave, todo sigue igual. El
estado de la clave (caducidad o rechazo) se guarda en una marca de `garmin.metricas` y `GET /api/v1/cuenta` lo devuelve
solo a la cuenta propietaria, que lo ve como aviso en la cabecera del panel.

## Contexto técnico (Technical Context)

**Lenguaje/versión**: Python 3 del `.venv`; React y TypeScript en `frontend/`; Next.js en `app/` (puente de Amplify)

**Dependencias principales**: biblioteca estándar (`urllib.request`) para la API personal, sin dependencias nuevas; `garminconnect` sigue para lo que no cubre

**Almacenamiento**: PostgreSQL, esquema `garmin`, sin migraciones: la marca del estado de la clave va en `garmin.metricas` con nombre que empieza por «_» (no va al dashboard), como `_freno_sync_nube`

**Pruebas**: al final de la implementación (decisión del propietario): pruebas unitarias del cliente personal y del mixto con respuestas sintéticas, de la marca y del aviso; `comprobar.py ci`, Vitest, Playwright y `node --test app/_lib/`

**Plataforma**: PC (Windows) y Lambda `garmin-claude-panel`

**Objetivos de rendimiento**: una sincronización no tarda más que hoy; un solo token por proceso

**Restricciones**: la clave y el token nunca salen del proceso; nada se escribe en Garmin; sin `--borrar-eliminadas`; sin reintentos en bucle

**Alcance**: sincronización (PC y nube), `GET /api/v1/cuenta`, cabecera del panel (`AppLayout.tsx`), puente de Amplify

## Comprobación de la constitución (Constitution Check)

- **I. La media maratón manda**: cumple; datos de la preparación con menos cortes, sin cambiar plan ni objetivos.
- **II. Privacidad (no negociable)**: cumple; clave y token solo en memoria, sin registros ni respuestas; solo se llama a `personal.connectapi.garmin.com`; datos sintéticos en las pruebas.
- **III. Decide el usuario**: cumple; spec aprobada con sus decisiones; la clave la crea y la pone él; nada se escribe en Garmin.
- **IV. En español**: cumple.
- **V. Un solo sitio para cada dato**: cumple; mismas tablas y formas; el estado de la clave en una sola marca.
- **VI. Una interfaz conectada**: cumple; el aviso sale de la API y la web solo lo pinta.
- **VII. Verificado y documentado**: cumple; pruebas al final y registro en `ARQUITECTURA.md`, `CHANGELOG.md` y `docs/criterios.md`.
- **VIII. Git**: cumple; rama `feature/0107-api-personal-garmin`, commits por fase, sin push ni merge sin «pásalo».
- **IX. Agentes**: cumple; Claude hace el flujo completo (sin Codex en este cambio).

## Diseño

### Cliente personal (`garmin_personal.py`)

- `ClientePersonal(clave, abrir=urllib)`: `_token()` hace `POST /personalapitoken-service/personal-api/personal-api-key/token` con `Authorization: ApiKey <clave>` y guarda el token en memoria hasta su caducidad (24 h); ante un 401 pide otro **una vez**.
- Métodos con el nombre que usa hoy `sync_service.py`: `get_activities_by_date`, `get_activity`, `get_sleep_data`, `get_hrv_data`, `get_all_day_stress`, `get_body_battery`, `get_heart_rates`, `get_steps_data`, `get_body_composition` y `get_max_metrics_range`. Cada uno llama al endpoint de la tabla de `research.md` y adapta la respuesta a la forma que guarda la base hoy.
- Errores propios sin texto de Garmin ni cabeceras: `ClaveRechazada` (401/403 tras renovar), `Limitado` (429), `FalloPersonal` (otros).
- `caducidad()`: la fecha que dé Garmin al pedir el token, si la da; si no, `GARMIN_PERSONAL_API_KEY_CADUCA`.

### Cliente mixto

- `ClienteMixto(personal, abrir_actual)`: `__getattr__` devuelve el método personal si está en `CUBIERTOS` y, si no, el del cliente actual, que se abre la primera vez; si abrirlo falla, lanza `ApartadoNoDisponible` en cada llamada sin volver a intentar abrirlo.
- `saltados`: lista de apartados que no se pudieron pedir; el resumen de la sincronización la enseña («Saltado: estado de entrenamiento, …»).
- Un apartado de `CUBIERTOS` que no se pueda adaptar sin perder datos se quita de `CUBIERTOS` y se apunta en Pendientes (FR-005).

### Dónde se construye

- **PC**: `garmin_sync.py` y `garmin_details.py` usan `garmin_client.conectar_mixto(tokens)`: con `GARMIN_PERSONAL_API_KEY` en `.env`, el cliente mixto (el actual con los tokens de `.garmin_tokens`); sin ella, `conectar()` como hoy.
- **Nube**: el puente (`app/api/v1/[...path]/route.js`) añade `clave_personal_garmin` y `caducidad_clave_garmin` al evento solo en `POST /api/v1/sync` y solo para la cuenta propietaria, como hoy con `credenciales_garmin`. `lambda_handler.py` la pasa a una variable de contexto y `SincronizadorNube` construye el cliente mixto con el actual abierto con usuario y contraseña. Publicar entrenamientos no cambia.
- `sync_runner.py` no cambia: los programas leen `.env`.

### Estado de la clave y aviso

- Marca `_clave_garmin` en `garmin.metricas`: `{estado: ok|rechazada|limitada, caduca: AAAA-MM-DD|null, cuando}`; la escribe cada sincronización con la API personal.
- `cuenta_service.perfil()` añade `garmin_clave: {estado, caduca, dias}` solo si `exigir_propietario` lo permite; a otras cuentas, nunca.
- `AppLayout.tsx`: con `dias <= 7` o `estado != ok`, un aviso en la cabecera con el enlace a `https://connect.garmin.com/app/settings/personalApiToken`; sin scroll horizontal a 375 px.

### Orden «comprobar»

- `backend/app/cli/garmin_personal.py comprobar`: pide el token, lee actividades de 7 días y dice «Conexión correcta: N actividades» o el fallo; no abre la base.
- `backend/app/cli/garmin_personal.py formas`: para la investigación de la fase 0, escribe en `specs/0107-api-personal-garmin/formas/` (ignorado por git) **solo los nombres y tipos de los campos** de cada respuesta, nunca valores, para compararlos con lo que guarda la base.

## Estructura

### Documentación

```text
specs/0107-api-personal-garmin/
├── spec.md
├── plan.md
├── research.md      # endpoints, parámetros y correspondencia de campos (fase 0, con «formas»)
├── quickstart.md    # cómo poner la clave y comprobarlo
└── tasks.md
```

### Código

```text
backend/app/integrations/garmin_personal.py   # nuevo: cliente personal y mixto
backend/app/integrations/garmin_client.py     # conectar_mixto
backend/app/cli/garmin_personal.py            # nuevo: comprobar y formas
backend/app/cli/garmin_sync.py, garmin_details.py
backend/app/services/sync_service.py          # resumen con «Saltado»; marca de la clave
backend/app/services/sync_nube.py, backend/app/lambda_handler.py
backend/app/services/cuenta_service.py, backend/app/schemas/cuenta.py (+ openapi y tipos regenerados)
app/api/v1/[...path]/route.js                 # clave personal solo en POST /sync del propietario
frontend/src/components/layout/AppLayout.tsx  # aviso
.env.example, infra/README.md, .gitignore     # variables y carpeta formas/
backend/tests/unit/, frontend/ y app/_lib/    # pruebas (al final)
```

**Decisión de estructura**: el cliente mixto imita la interfaz de `garminconnect`, así `sync_service.py` casi no cambia y la sincronización sin clave queda exactamente igual (FR-007).

## Riesgos

- **Formas distintas** entre la API personal y los endpoints de `garminconnect`: se miden con `formas` antes de adaptar; lo costoso se queda en el método actual.
- **Límites de Garmin** desconocidos: un solo token por proceso y sin reintentos en bucle.
- **Clave en el puente**: mismo tratamiento que `GARMIN_CLAVE`; una prueba de `node --test` comprueba que no va a otras rutas ni a otras cuentas.
