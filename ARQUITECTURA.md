# Arquitectura del proyecto garmin-claude

Documentación completa del proyecto: qué hace cada fichero, de dónde salen los datos, cómo se transforman y cómo se pinta el dashboard.

> **Regla del proyecto:** cada cambio en el código (scripts, plan, pestañas, reglas del entrenador) debe reflejarse en este documento en la misma sesión.

---

## 1. Visión general

```
 Garmin Connect ──► backend/app/cli/garmin_login.py (1 vez) → .garmin_tokens
        │
        ▼
 cli/garmin_sync.py · cli/garmin_details.py ──► services/sync_service.py ──┐
                                                                           ▼
                                          repositories/ ◄──► PostgreSQL local, esquema garmin
                                                                           │
                         services/ y domain/calculations/ (todos los cálculos)
                                     │                              │
                                     ▼                              ▼
                  API 127.0.0.1:5182 (/api/v1/)        servicios y repositorios
                                     ▲                              │
                                     │                              ▼
        frontend 127.0.0.1:5180 (solo pinta)          web de React (única interfaz)
```

`scripts/entrenamientos/` y `scripts/material/` son aparte: manuales y los únicos que escriben en Garmin.

### 1.1 Backend, frontend y base (specs 0089 y 0091)

| Parte | Qué hace |
|---|---|
| `backend/app/domain/` | Todos los cálculos (`calculations/`), la forma del plan y los errores. Sin SQL, HTTP ni Garmin. |
| `backend/app/services/` | Casos de uso: dashboard y su caché, vistas, plan, notas y comidas, peso, báscula, sincronización y la proyección de las vistas. |
| `backend/app/repositories/` y `integrations/` | La base (siempre filtrando por usuario), Garmin Connect, tokens, y el lanzamiento de la sincronización. |
| `backend/app/api/` | API local FastAPI en `127.0.0.1:5182`: `/api/v1/` con health, dashboard, vistas, comparacion, plan (leer, cambiar, crear y borrar entradas), notas, comidas, peso, báscula, sync, docs y openapi.json. Contrato generado: `docs/openapi-v1.json`. No hay rutas anteriores a `/api/v1/`. |
| `backend/app/cli/` | Las órdenes: `garmin_login.py`, `garmin_sync.py`, `garmin_details.py`, `backfill_stats.py`, `datos.py`, `plan.py`, `servidor_local.py` y `dashboard_al_dia.py`. |
| `backend/db/` | Esquema (`schema.sql`) y migraciones. |
| `frontend/` | La web en React y TypeScript (`src/`, ver §1.2), `montaje.py` (compila React y deja en `frontend/dist/` una web que obtiene sus datos de la API local) y `serve.py` (la sirve). No calcula. |
| `ui/*.js` | Ya no van en la página ni alimentan ninguna app: son solo la referencia de las pruebas de equivalencia del backend y del frontend (spec 0095). |

Capas: `api → services → domain`; el backend no importa `frontend/` ni `ui/`. `comprobar.py topologia` impide que el frontend toque la base o Garmin o vuelva a calcular, que quede Python de producto en la raíz y que se nombre la base remota anterior; `comprobar.py contrato` comprueba el OpenAPI.

**Base (spec 0091).** Solo el PostgreSQL local. `repositories/connection.py` toma `GARMIN_DB_URL` (entorno o `.env`), admite únicamente `localhost`, `127.0.0.1` o `::1`, rechaza cualquier otro antes de conectar y no prueba otra base si falla. Los errores nunca llevan la cadena.

**Arranque.** `cli/servidor_local.py` monta `frontend/dist/` (ignorado por git), lanza la API y `frontend/serve.py`, y al cerrarse cierra los dos. No lee la base ni atiende peticiones.

**PDF mensual de entrenamientos (spec 0098).** Pestaña «Entrenamientos» (`frontend/src/features/entrenamientos/`) y dos rutas: `POST /api/v1/entrenamientos-pdf/interpretar` (el PDF como cuerpo `application/pdf`, máximo 10 MB solo en esta ruta) y `POST /api/v1/entrenamientos-pdf/publicaciones` (cabecera `Idempotency-Key`). `services/importador_pdf_entrenamientos.py` saca el calendario con `pypdf` a partir de la posición de cada texto (la fecha sale de la casilla y se comprueba que cada fila empiece en lunes; vale con columnas de anchos distintos y el número en la esquina). `services/notacion_entrenamientos.py` lee con reglas fijas la notación habitual («Series: 6 x 1000 m (rec 2’)», «10’ calentamiento», «55’ rodaje»); lo que no es de correr se enseña como no creable, y solo lo que las reglas no entienden entero va a `integrations/ollama_local.py`, que pide a Ollama, en loopback, los pasos con un esquema JSON; lo que no está en el texto se descarta y se avisa. El PDF no se guarda. `services/publicacion_entrenamiento.py` solo escribe en Garmin (`integrations/garmin_entrenamientos.py`: subir y programar un entrenamiento de carrera) con `confirmada: true`; nunca reintenta una subida incierta y repetir la clave devuelve lo guardado. Lo creado sin programar se puede reprogramar (`POST …/publicaciones/{clave}/programar`) sin volver a subir. No se estima la duración de una distancia sin ritmo y una casilla de más de 2.000 caracteres no se puede crear. No envía el entrenamiento al reloj. Variables opcionales: `GARMIN_OLLAMA_URL`, `GARMIN_OLLAMA_MODELO` (por defecto `qwen3.5:4b`, que hay que tener instalado) y `GARMIN_OLLAMA_SEGUNDOS` (120).

**IMC en la báscula (spec 0101).** `garmin.bascula.imc` guarda el IMC que da la báscula (opcional, de 10 a 80; no se calcula). Se apunta con `datos.py bascula … imc=` o la API y se ve en Peso, con su diferencia y en el historial. Una base anterior necesita `backend/db/migrations/0101_imc_bascula.sql` **antes** de arrancar el código nuevo.

**Plan y calendario de Garmin (spec 0100, implementado sin verificar).** La pestaña PLAN tiene dos acciones separadas. «Descargar plan desde Garmin» lee el calendario y los entrenamientos de un intervalo (como mucho un año) y guarda una copia local sin duplicados; no escribe en Garmin y, si falla, conserva la copia anterior y dice que no está al día. «Sincronizar plan» compara esa copia con las sesiones de `plan_sesiones` y clasifica cada una como coincidente, solo en el plan, solo en Garmin, modificada, cancelada, posible duplicado o conflicto. Nada se aplica sin elegir la decisión, ver el resumen y confirmar cuántas escrituras en Garmin son. Solo se crea, actualiza o borra: «Borrar del plan» elimina la fila de `plan_sesiones` (y su copia descargada si ya no está en Garmin), sin marcar ni ocultar; en Garmin no se borra ni se desprograma nada. «Conservar ambas» guarda en el plan la sesión de Garmin que no está en él. Cada llamada va detrás de su estado guardado; si no se sabe cómo acabó queda «incierta», se comprueba o se apunta a mano y no se reenvía. La previsión base no se compara ni se escribe. Antes de arrancar este código hay que aplicar `backend/db/migrations/0100_plan_garmin.sql`.

**PLAN con varias sesiones por día (spec 0099).** Cada publicación aceptada queda en `garmin.plan_sesiones` con la versión confirmada (nombre, deporte y pasos), escrita en la misma transacción que la reserva y antes de llamar a Garmin; la fase (`reservada`, `creando`, `creada`, `programando`, `resuelta`) se guarda antes de cada llamada. Solo se ofrece reprogramar cuando consta que se creó y que no se programó; un resultado incierto no se reenvía. Tras enviar, solo una respuesta de rechazo de Garmin (4xx, límite de peticiones o sesión rechazada) se trata como «no hecho»; una respuesta ilegible queda como resultado desconocido. Cada transición exige el número de intento (y, al cerrar una operación abandonada, la fase y la caducidad leídas). **La misma sesión no se publica dos veces:** la reserva compara usuario, fecha, deporte y pasos normalizados (sin el nombre), con un índice único parcial sobre su huella; solo un fallo seguro libera esa fecha y ese contenido. Si hubiera dos filas iguales anteriores, ninguna se reintenta. La marca de caché cambia también cuando una operación a medias caduca, aunque no se escriba nada. `GET /api/v1/entrenamientos-pdf/publicaciones` recupera lo pendiente leyendo solo la base. `/api/v1/vistas` (versión 17) añade `planPestana.diasPorFecha`: por fecha, la previsión base, las sesiones publicadas, las creadas sin programar y las actividades; `agenda`, la nutrición y los kilómetros previstos siguen saliendo del plan base. Una actividad solo se atribuye a una sesión cuando es la única de su deporte ese día; con varias sesiones o varias actividades, quedan «sin asignar» y el día no se da por hecho hasta que hay tantas actividades como sesiones. No se importan cambios hechos en Garmin Connect (0099/P1), ni se reconoce como repetida una publicación que equivalga a la previsión base o a un histórico sin pasos (0099/P3). Antes de arrancar este código hay que aplicar `backend/db/migrations/0099_plan_sesiones.sql`.

### 1.2 Web de React (spec 0093)

React 19, TypeScript estricto, Vite, Tailwind, TanStack Query, React Router con «#» y ECharts en SVG. Las versiones exactas están en `frontend/package-lock.json`; la versión de Node, en `frontend/.nvmrc`.

| Carpeta de `frontend/src/` | Qué tiene |
|---|---|
| `app/` | Arranque, proveedores y rutas de las diez pestañas; la fuente de datos es siempre la API local. |
| `api/` | El único cliente de `/api/v1/`, con los tipos generados de `docs/openapi-v1.json`, ETag y escrituras. |
| `data/` | La fuente conectada: la API local. |
| `features/` | Una carpeta por pestaña, más las fichas. |
| `components/` | Comunes, gráficas y disposición. |

**Montaje.** `montaje.py` compila solo cuando cambia el código (huella de las entradas) y ejecuta `npm ci` si hace falta, así que **para abrir el dashboard hace falta Node**; el servidor que entrega la web no lo usa.

- Conectada (`montaje.py dist`): `frontend/dist/` con `config.js`; la sirve `serve.py` en 5180 y pide a la API en 5182.

**Comprobaciones.** `comprobar.py topologia` vigila capas, ciclos, que solo `api/` haga peticiones, que ECharts solo esté en `components/charts/`, que no haya direcciones externas ni HTML sin escapar. En `frontend/`: `npm run typecheck`, `lint`, `format:check`, `test` y `test:e2e`.

**Vistas.** `services/vistas_service.py` compone lo que pinta cada pestaña (proyección de `proyeccion_vistas.py`, más Peso, Artículos y coherencia); la web las pide a `/api/v1/vistas`.

**Cambiar de pestaña (specs 0090 y 0091).** `services/dashboard_cache.py` guarda la última lectura con una marca al azar, que `/api/v1/dashboard` devuelve en `ETag`. La página la envía en `If-None-Match` y, si sigue vigente, recibe `304` sin cuerpo y pinta con lo que tiene. La marca cambia cuando cambia la huella de las tablas (`repositories/huella.py`) o el día, con `?fresco=true` (botón de recargar), tras sincronizar y al reiniciar. Si cambian los ficheros del programa, la respuesta lleva `capabilities.reiniciar` y la página pide reabrirlo.

**Variables:** `GARMIN_DB_URL`, `GARMIN_USUARIO`, `GARMIN_API_ORIGIN` (solo loopback) y `GARMIN_API_LOG`.

**Pruebas:** `backend/tests/` (`python -m unittest discover -s tests -t .` desde `backend/`, con la raíz y `backend/` en `PYTHONPATH`) y `frontend/tests/`, todas con datos inventados.

**Auditoría de rendimiento (spec 0096):** `backend/tests/performance/auditoria/` mide con datos inventados y una base PostgreSQL desechable, sin `.env`, sin Garmin y sin tocar producción: `python -m backend.tests.performance.auditoria --perfil base --salida CARPETA [--capa arranque|api|sql|perfiles|web|escala|sync]`. La web se mide con `frontend/tests/performance/auditoria.cjs`; las capas `arranque`, `web` y `escala` usan los puertos 5180 y 5182 y no miden si están ocupados. Órdenes y duraciones en `specs/0096-auditoria-rendimiento/quickstart.md`; resultados y prioridades, en su `informe-final.md`. Sus pruebas entran en `comprobar.py ci`.

**Lectura y vistas a escala (spec 0096, ampliación):** `garmin_data.leer_todo` lee de forma incremental (id y `actualizado` de todas las filas; `datos` y `detalle` solo de las nuevas o cambiadas) y trae solo las claves del resumen que usa el cálculo. El detalle sale de `actividades.detalle_compacto`, que mantiene un disparador de `schema.sql` (claves usadas y seis columnas de las series); sin la columna se lee como antes. `dashboard_cache` guarda las vistas sin la ficha de cada actividad: la web la pide al abrirla con `GET /api/v1/vistas/actividad/{id}` y la cabecera usa `GET /api/v1/estado`, así que la página ya no pide `/dashboard`. `connection.Conjunto` reutiliza conexiones (máximo 4) en el ciclo de vida de la API y `HuellaDeCodigo` reutiliza el escaneo hasta 2 s. `backend/app/cli/copia.py` crea, verifica y restaura copias de seguridad fuera del proyecto (`backend/db/README.md`).

**Fixtures del frontend React (spec 0093, en curso):** `frontend/tests/fixtures/generar.py` guarda en `completo/`, `minimo/` y `errores.json` las respuestas de la API v1 con repositorios en memoria y fecha fija; `test_fixtures.py` comprueba que son las del generador y que no llevan nada sensible. Con ellos, `frontend/tests/lib/` (servidor y navegador por CDP, sin dependencias) mueve `visual/capturar.cjs` (referencia visual de la web anterior en `visual/referencias/`) y `performance/benchmark.cjs` (cinco ejecuciones por flujo; referencia en `performance/referencia.json`).

---

## 2. Inventario de ficheros

### 2.0 Descarga, comparación y sincronización del plan (spec 0100)

| Fichero | Función |
|---|---|
| `backend/app/api/v1/plan_garmin.py` | Rutas `/api/v1/plan-garmin`: estado, descarga, diferencias, comparación, preparar, confirmar, operaciones, resolver y reintentar. |
| `backend/app/schemas/plan_garmin.py` | Formas de las peticiones y respuestas; ninguna lleva usuario ni credenciales. |
| `backend/app/domain/calculations/comparacion_plan.py` | Comparación pura: huellas, identidad, categorías y operaciones que admite cada decisión. |
| `backend/app/services/descarga_plan_garmin.py` | Descarga de solo lectura. |
| `backend/app/services/comparacion_plan_garmin.py` | Compara la base local y guarda el resultado. |
| `backend/app/services/sincronizacion_plan.py` | Preparar, confirmar, resolver y reintentar. |
| `backend/app/integrations/garmin_plan.py` | Calendario de Garmin, conversión de pasos y las escrituras (actualizar y mover). |
| `backend/app/repositories/plan_garmin.py` | Copia de Garmin, descargas y sesiones del plan. |
| `backend/app/repositories/sincronizacion_plan.py` | Diferencias y operaciones, con transiciones condicionadas. |
| `backend/db/migrations/0100_plan_garmin.sql` | `plan_sesiones.cancelada_en` y las cuatro tablas `plan_garmin_*`. |
| `backend/db/migrations/0100_plan_garmin_borrar_canceladas.sql` | Borra definitivamente las sesiones que quedaron marcadas como canceladas. |
| `backend/db/migrations/0101_imc_bascula.sql` | Columna `bascula.imc` (spec 0101). Idempotente. |
| `frontend/src/features/plan/` (`PlanGarmin`, `ComparacionPlanGarmin`, `SincronizarPlanGarmin`, `EstadoSincronizacion`, `HistorialSincronizacion`, `api.ts`, `usePlanGarmin.ts`) | La sección de PLAN. |

### 2.1 Descarga desde Garmin

| Fichero | Función | Cuándo se ejecuta |
|---|---|---|
| `backend/app/cli/garmin_login.py` | Pide email, contraseña y MFA en la terminal y guarda **solo los tokens** en `.garmin_tokens`. La contraseña no se guarda. | Una vez, o cuando caduquen los tokens. |
| `backend/app/cli/garmin_sync.py` | Guarda en la base local los datos diarios desde el último día guardado hasta hoy (y rellena huecos), las actividades nuevas y cambiadas, el perfil, la báscula, el umbral de lactato, el VO2 máx. y las predicciones de carrera. | A mano, desde el botón del dashboard o los lanzadores. |
| `backend/app/cli/garmin_details.py` | Descarga el detalle de las actividades (vueltas, zonas de FC, series, gráficas, series de gimnasio, clima): solo los apartados que falten. | Justo después de `garmin_sync.py`. |
| `backend/app/cli/backfill_stats.py` | Rellena histórico de `stats`, `sleep` o `hrv` desde una fecha. Salta los días ya guardados, salvo los 3 últimos. | Manual, para rellenar huecos. |

#### `garmin_sync.py` en detalle

- **Modo incremental (spec 0025):** `BD.ultimo_dia()` busca en la base local el último día con `stats` y `dias_a_sincronizar()` calcula los días desde ese día hasta hoy, con un mínimo de **7** (Garmin completa los datos tarde; spec 0051). Si no hay datos, baja **90 días**. Así no quedan huecos aunque pasen días sin sincronizar. Si son más de 3 días, hace una pausa de 0,3 s entre días. La salida y `sync.log` dicen desde qué fecha sincroniza y cuántos registros ha guardado. `--days N`, `--since FECHA` y `--activities-only` mandan sobre el cálculo automático.
- **Datos diarios** (tabla `garmin.diario`, una fila por fecha y tipo, con la respuesta completa en `jsonb`):

  | Tipo | Método de la API |
  |---|---|
  | `stats` | `get_stats` |
  | `sleep` | `get_sleep_data` |
  | `heart_rate` | `get_heart_rates` |
  | `stress` | `get_all_day_stress` |
  | `body_battery` | `get_body_battery` |
  | `hrv` | `get_hrv_data` |
  | `spo2` | `get_spo2_data` |
  | `respiration` | `get_respiration_data` |
  | `steps` | `get_steps_data` |
  | `training_readiness` | `get_training_readiness` |

- **Conexión primero:** si la base local no responde, se para antes de pedir nada a Garmin. Ningún dato pasa por ficheros.
- **Huecos (spec 0051):** `huecos()` busca los pares día y tipo sin fila en los últimos **90 días**, desde el primer día guardado de cada tipo y antes de los días que ya se repasan, y los vuelve a pedir con una pausa de 0,3 s. Una respuesta vacía ya guardada no es un hueco. `--activities-only` no los busca.
- **Actividades:** tabla `garmin.actividades`, una fila por actividad. Cada una lleva un campo `_details` con la respuesta de `get_activity`. `sincronizar_actividades()` pide una sola lista de los últimos **30 días** como mínimo (spec 0051):
  - **Nuevas:** se guardan.
  - **Cambiadas:** `cambios()` compara nombre, tipo, inicio, distancia (al metro) y duración (al segundo). Se mezcla lo nuevo sobre lo guardado. Si cambia algo más que el nombre, antes se vuelve a bajar el detalle; lo que falle conserva el valor anterior.
  - **Repasadas (spec 0069):** las ya guardadas de los últimos **7 días** (`VENTANA_REPASO`) se vuelven a bajar enteras, resumen y detalle, aunque no hayan cambiado, porque Garmin recalcula después VO2, carga o efecto aeróbico. Se cuentan como «repasadas» en el resumen; si una falla, conserva lo guardado.
  - **Borradas en Garmin:** solo se avisa, con el número y la fecha. Se borran de la base únicamente con `--borrar-eliminadas`. El primer día del periodo no se mira.
  - Si la lista falla o llega vacía, no se marca ni se borra nada.
- **Métricas** (tabla `garmin.metricas`, una fila por nombre): `perfil`, `dispositivos`, `composicion` (báscula, último año), `lactato` (dos años en tramos de 364 días; la API no admite más de 366), `vo2max` (diario, último año; spec 0068) y `predicciones` (diarias del último año + la de hoy; spec 0068).
- **Pesos** (tabla `garmin.pesos`): salen de `composicion`. En el periodo que cubre la respuesta manda Garmin; lo anterior y lo apuntado a mano se conservan.
- **Registro:** escribe en `sync.log` (`logging`). Cada fallo se registra como `WARNING` y no detiene el proceso.

#### `garmin_details.py` en detalle

- Pide a la base qué apartados tiene cada detalle (`BD.claves_detalle()`) y, de las actividades a las que les falta alguno (`incompletos()`), llama solo a los que faltan (spec 0051):
  - `splits` → vueltas (`lapDTOs`)
  - `hr_zones` → tiempo por zona de FC
  - `exercise_sets` → series de gimnasio (solo si el tipo contiene «strength»)
  - `series` → muestras de ritmo, FC, cadencia, potencia y elevación (`maxchart=300`)
  - `weather` → temperatura, humedad y viento
- Pausa de 0,3 s entre llamadas (`bajar_detalle()`). Un fallo no interrumpe: queda en el log, el resto se guarda (`BD.guardar_detalle()` conserva lo que ya había) y lo que falta se reintenta en la siguiente ejecución.

### 2.2 Escritura en Garmin

#### Scripts de entrenamientos (referencia): `scripts/entrenamientos/`

Ejemplos reales que **crean entrenamientos en Garmin Connect**, los programan y los envían al reloj. Están versionados y se usan como **plantilla** para sesiones nuevas (spec 0002). Su [README](scripts/entrenamientos/README.md) explica el patrón de cada uno.

- **Protección:** ninguno toca Garmin salvo que se ejecute con `--ejecutar`. Sin esa opción, muestra su descripción y sale.
- **Módulo común:** `garmin_comun.py` (spec 0012) tiene lo que todos repetían: `proteger(doc, fichero)` (la protección `--ejecutar`), `conectar()` (login con `ROOT / ".garmin_tokens"`, con `ROOT = Path(__file__).resolve().parents[2]`), `PACE`, `RUN`, `ritmo(lento, rapido)` y `rango(m, s, d=5)` (ritmo objetivo), `borrar(api, ids)` y `subir(api, nombre, fecha, pasos, duracion)` (crea, sube, programa y envía al reloj). Los scripts lo importan con `from garmin_comun import …`; funciona porque Python añade la carpeta del script a la ruta de búsqueda. Un script nuevo solo describe el entrenamiento.
- **Fechas e IDs:** son de entrenamientos pasados. Los IDs que borran están marcados como `OBSOLETO`.

| Fichero | Patrón | Ejemplo original |
|---|---|---|
| `garmin_comun.py` | Módulo común, no es un entrenamiento. | — |
| `arnes.py` | Prueba sin Garmin (spec 0020): bloquea la red, sustituye `garminconnect.Garmin` por un falso que anota las llamadas y ejecuta un script con `--ejecutar`. Imprime solo la huella. | — |
| `huellas.json` | Huella de lo que envía cada script; la compara `comprobar.py entrenamientos`. | — |
| `create_workout_10x400.py` | Grupo de repetición sin ritmo objetivo. | «10x400 m» (30/11). |
| `create_workout_300_800.py` | Dos distancias con ritmo objetivo por paso; borra una versión anterior. | «4x(300+800) suave» (18/11). |
| `create_club_november.py` | Varias sesiones en una ejecución, con una función `sesion()` que pone calentamiento y enfriamiento. | 5x(300+500) (18/11) y 5x1000 (25/11). |
| `create_club_5x1000_progresivo.py` | Pasos en bucle con ritmo que baja serie a serie. | 5x1000 de 6:00 a 5:20 /km (25/11). |
| `create_zara_race.py` | Un paso por km con descripción y final abierto (`lap.button`). | Zara 10K km a km (22/11). |
| `create_pista_diciembre.py` | Varias sesiones con calentamiento (la técnica va dentro, sin paso propio) y enfriamiento hasta pulsar LAP; series en grupos de repetición con ritmo ±5 s/km y el tiempo de cada repetición en la descripción; pasos numerados correlativos con la clase `Pasos`. | Pista de diciembre: 2, 9, 16, 23 (test VAM) y 30/12. |
| `create_pista_9_12_suave.py` | Sustituye una sesión ya enviada (`ANTERIOR`) por su versión suave con los ritmos del plan (`ritmo(lento, rápido)`), con la misma clase `Pasos`, calentamiento y enfriamiento hasta LAP. Ejecutado el 3/12 para la pista del 9/12. |

#### Material: `scripts/material/`

| Fichero | Qué hace |
|---|---|
| `scripts/material/assign_novablast.py` | Crea la zapatilla «ASICS Novablast 4» (límite 800 km) si no existe, la asigna a todas las carreras desde el 20/05/2026 y la pone por defecto. Con protección `--ejecutar` y en git desde la spec 0021 (antes estaba en la raíz y fuera de git). Ver su [README](scripts/material/README.md). |

### 2.3 Dashboard

| Fichero | Función |
|---|---|
| `backend/app/services/dashboard_service.py` | `construir()`: lee la base (`garmin_data.leer_todo()` y el plan), lo valida, construye `rows`, `DET` y `PL` y llama al entrenador (`domain/calculations/resumen.py`). |
| `backend/app/repositories/training_plan.py` | **El plan de entrenamiento** (spec 0040, ver §6): `leer()`, `cambiar()` y borrado, validando el plan entero antes de escribir y con control de versión. La orden de terminal es `backend/app/cli/plan.py` (`ver`, `poner`, `borrar`). |
| `backend/db/schema.sql` | Esquema `garmin` para una instalación nueva: usuarios y roles, tablas de Garmin, `plan`, `plan_historial` y su disparador. RLS sin políticas. |
| `backend/db/migrations/0060_bascula.sql` | Tabla `bascula` (spec 0060). Idempotente; ya aplicada. |
| `backend/db/migrations/0064_comidas.sql` | Tabla `comidas`, la agenda de comidas (spec 0064). Idempotente; ya aplicada. |
| `ui/comparar.js` | Comparar entrenamientos (spec 0081): `compararActividades(a, b)` (referencia = la más antigua; filas con `ref`, `nueva`, `dif`, `pct`, `sentido`, `color`, `sinDatos` y `barra`), `familiaComparar()` y `metricasComparar()` (métricas por deporte: ritmo, velocidad, natación, sin distancia u otros), `condicionesComparar()` (condiciones parecidas y avisos de cautela; umbrales en `CMP_U`), `resumenComparacion()` (3–5 frases por reglas, solo con las cifras de la comparación), `textoParaClaude()` (sin nombre, fecha ni lugar), `marcarComparar()` y `avisoComparar()`. Formatos: `fmtValorCmp`, `fmtDifCmp`, `fmtPctCmp`. Sin DOM y sin red; marca `/*__COMPARAR_JS__*/`, después de `ui/actividad.js`. |
| `ui/comparar_pruebas.js` | Casos de prueba de `ui/comparar.js` con Node (spec 0081); lo lanza `comprobar.py comparar`. |
| `ui/peso.js` | Pestaña Peso (spec 0060): `basculaDatos()` (última medición, diferencia de cada valor con la anterior y si mejora o empeora según `CAMPOS_PESO`, series, historial) y `proximaRevision()` (el lunes siguiente a la última medición, nunca antes de hoy). Sin DOM. |
| `backend/db/migrations/0057_usuarios.sql`, `0057_deshacer.sql` | Usuarios, roles y `user_id` (spec 0057) sobre una base anterior, y vuelta atrás (solo con un usuario). Se aplican una vez, dentro de una transacción. |
| `backend/app/domain/calculations/resumen.py` | Motor del **Resumen**: calcula veredicto, mensajes, KPI, volumen semanal y acciones. Devuelve solo datos ya redactados. |
| `frontend/serve.py` | Servidor HTTP local sin caché (`no-store`), solo en `127.0.0.1`. Uso: `python frontend/serve.py [puerto] [carpeta]`. |
| `comprobar.py` | Comprobaciones automáticas (specs 0005, 0010, 0016, 0020 y 0023). `docs`: `docs/ingenieria-inversa.html` menciona cada fichero de git, modo, pestaña, skill, regla, sección y parte del plan, hueco y spec cerrada (en el historial y en la auditoría), y no carga nada externo; `specs` lo ejecuta al final, después de `reglas`. `reglas`: cada `.py` y `.bat` del proyecto está en `paths:` de `python.md`/`lanzadores.md`, ningún patrón coge ficheros de `.venv` y aviso si un patrón no coincide con nada; `specs` lo ejecuta al final. `entrenamientos [actualizar]`: ejecuta cada `scripts/entrenamientos/create_*.py` en `arnes.py` y compara con `huellas.json`. `plan`: valida el formato de `plan.json` (ver §6.1). `specs`: en cada spec cerrada, criterios marcados, tareas hechas, «Revisión al cierre» y estado `hecho` de los ítems de backlog resueltos; desde la spec 0076 reconoce también las de Spec Kit (`plan.md` y `tasks.md`: ninguna tarea sin `[X]`, ningún `[NEEDS CLARIFICATION]`, línea de cierre en el registro y pendientes `NNNN/Bn` o `NNNN/Pn` citados en `hecho`), exige 4 cifras en cada carpeta y avisa si `create-new-feature.ps1` vuelve a numerar con menos. Desde la spec 0077, a una spec de Spec Kit a medio hacer solo le pide `spec.md` (`plan.md` y `tasks.md`, al cerrarla), y `reglas` deja fuera `.claude/worktrees/` (las copias de trabajo de las sesiones de Claude), así que también sale en OK desde la carpeta principal; `docs` reconoce las specs cerradas de los dos formatos (`**Estado:** cerrada` y `**Estado**: cerrada`). `retirado` (spec 0095): falla si reaparece algo retirado (apps, HTML sin conexión, snapshots). `servidor` (specs 0058 y 0091): ejecuta las pruebas de contrato de la API con repositorios en memoria y un ejecutor falso (host, origen, cabecera `X-Notas`, una sola sincronización a la vez, sin parámetros y sin la salida de error de los programas); no llama a Garmin ni a la base. `git` (spec 0080): `core.hooksPath` = `.githooks` con sus tres hooks, las expresiones de `.githooks/comun.sh` iguales a las de `git.md` (`RAMA_CAMBIO`, `RAMA_ERRATA`, `MENSAJE`), el bloqueo de Claude Code registrado, la rama activa (de cambio si tiene commits sobre `origin/main`) con sus mensajes y el número de la rama, y una etiqueta `vAAAA.MM.DD-N` en cada merge de primer nivel de `main` desde `v2026.12.06-1`; `specs` lo ejecuta al final. `transferencia <handoff.md>` (spec 0084): solo lectura; valida el handoff entre agentes contra la copia en la que está `comprobar.py`: los 13 campos obligatorios completos, estado de fase conocido (`análisis`, `plan aprobado`, `tareas preparadas`, `implementación`, `verificación`, `cierre`, `bloqueada`), rama activa y copia oficial iguales a las del handoff, copia limpia, `core.hooksPath` = `.githooks` con sus tres hooks, commit base existente y antecesor de HEAD (aviso si después cambian otros ficheros además del handoff), spec existente en `aprobada` o `en curso` con la aprobación de la spec y la del plan en su registro (según la fase), siguiente tarea igual a la primera sin `[X]` de `tasks.md` y ninguna otra copia de trabajo en la misma rama. Sus 26 escenarios están en `specs/0084-flujo-handoff/pruebas_transferencia.py`, que trabaja en un clon temporal con la subida desactivada. Desde la spec 0085 también funciona con HEAD suelto (clona el commit, no la rama). `ci` (spec 0085): la matriz de CI, la misma en local y en GitHub Actions (`.github/workflows/ci.yml`). Cada entrada tiene identificador, obligatoriedad y requisitos (programa, módulo o fichero), que se miran **antes** de ejecutar: algunos modos salen con 0 y un aviso sin Node, y eso no puede contar como superado. Obligatorias: `sintaxis-python` (`compile()` de cada `.py` de git), `sintaxis-js` (`node --check` de cada `.js` de git), `specs` (sin encadenar las demás), `reglas`, `docs`, `git`, `comparar`, `entrenamientos` (necesita `garminconnect`, de `ci/requirements.txt`), `servidor`, `coherencia` con `ci/plan_ficticio.json`, `transferencia` (la batería de la spec 0084) y `contrato-ci` (siete matrices sintéticas que fijan el contrato). Opcional, siempre omitida con su motivo: `plan` (necesita la base). `retirado` es obligatoria. Cada una termina en `OK`, `ERROR` (salida distinta de 0 o excepción) u `OMITIDA`; sale con 0 solo si todas las obligatorias están en `OK`. `COMPROBAR_CI_SIMULAR="fallo:<id>,omision:<id>"` fuerza un fallo o una omisión sin ejecutarla, y con `GITHUB_STEP_SUMMARY` escribe allí la tabla. Con HEAD suelto (checkout de una PR), `git` toma la rama de `GITHUB_HEAD_REF`. Sus pruebas negativas: `specs/0085-ci-calidad-automatica/pruebas_ci.py`. Desde la spec 0086 la matriz tiene además `auditoria` (13 obligatorias). `auditoria <audit.md> [commit]` (spec 0086): puerta de integración de la auditoría independiente, solo lectura; sale con 0 solo si el informe es válido, vigente y aprueba. Exige los 13 campos, `spec.md`, `plan.md`, `tasks.md` y `handoff.md` de la spec, las tablas de comprobaciones (`superada`, `fallida` u `omitida` con motivo; la fila `ci` es obligatoria) y de hallazgos (ID, gravedad P0–P3, fichero y líneas, descripción, evidencia, impacto, resolución y estado), el riesgo con su nivel y el límite de dos correcciones más una verificación final. Deduce el veredicto: P0/P1 sin corregir, P2/P3 sin aceptar o una obligatoria sin superar dan `BLOQUEADA`; solo P2/P3 aceptados, `APROBADA CON OBSERVACIONES`; si no, `APROBADA`. El informe queda obsoleto si después del commit auditado cambia (confirmado o no, aunque se deshaga) algo que no sea el `audit.md` o el `handoff.md` de esa spec. Plantilla en `specs/0086-auditoria-independiente/audit.md` y casos en `pruebas_auditoria.py`, en un repositorio temporal. |
| `.github/workflows/ci.yml` | Workflow de GitHub Actions (spec 0085), «CI»: en cada PR contra `main` y a mano (`workflow_dispatch`). Ubuntu, Python 3.14 y la versión de Node de `frontend/.nvmrc`, `ci/requirements.txt`, `core.hooksPath` = `.githooks` y `comprobar.py ci`; después, en `frontend/`: `npm ci`, contrato, tipos, lint, formato, pruebas, las dos compilaciones, Playwright con axe y `npm audit` (spec 0093). `permissions: contents: read`, checkout completo (`fetch-depth: 0`, para `origin/main` y las etiquetas) y sin credenciales guardadas; una ejecución nueva de la misma PR cancela la anterior. Sin secretos: `.env`, `.garmin_tokens` y `data/` no están en git. El job se llama «calidad obligatoria»: el check estable **CI / calidad obligatoria**, preparado para el ruleset de `main` sin activarlo (0085/P1). |
| `ci/requirements.txt` | Dependencias de la matriz de CI con versiones exactas (spec 0085): `garminconnect` y `pydantic` con las suyas, para `entrenamientos` (el arnés bloquea la red: ni cuenta ni conexión). Sin `pg8000`. |
| `ci/plan_ficticio.json` | Plan inventado (spec 0085) para `coherencia` en CI: dos semanas de 2099, una tirada larga y una carrera ficticia, objetivo y peso inventados. Cuadra con la semana tipo del plan (dominio Python); un día cambiado, un objetivo distinto o una carrera retirada en un texto la hacen fallar (`pruebas_ci.py`). |
| `.claude/launch.json` | Configuración para el panel de previsualización: `dashboard` (puerto 5180). |

### 2.4 Lanzadores (Python desde la spec 0108)

| Fichero | Uso |
|---|---|
| `lanzador.py` | Lo común a los lanzadores (spec 0108): el Python de `.venv` (si se abren con otro, se relanzan con él), rutas relativas y pausa solo con consola. |
| `abrir_dashboard.py` | **Doble clic.** Arranca `backend/app/cli/servidor_local.py --abrir` (antes `Abrir dashboard.bat`). |
| `sincronizar.py` | Ejecuta sincronización y detalles sin ventana ni pausa. No está programado; la salida va a `sync_output.log`. |
| `actualizar_dashboard.py` | **Doble clic.** Ejecuta los dos pasos con mensajes (sync y detalles) y pausa si hay error. No genera nada más (spec 0095). |
| `backend/app/cli/dashboard_al_dia.py` | Sincroniza Garmin (`garmin_sync.py` y `garmin_details.py`) en un solo comando (specs 0073 y 0095), ver §9.4. |

### 2.5 Base de datos (spec 0031)

| Fichero | Descripción |
|---|---|
| `backend/app/repositories/garmin_data.py` | **Los datos de Garmin** (spec 0041): `BD` (escritura *upsert*; rehace la conexión si se cae), `leer_todo()` y los pesajes y la báscula (spec 0060; `BASCULA` fija los campos y sus rangos, los mismos que la tabla; el peso se copia como pesaje a mano en la misma transacción). Driver `pg8000`, Python puro. La orden de terminal es `backend/app/cli/datos.py` (`peso`, `quitar-peso`, `pesos`, `bascula`, `basculas`, `quitar-bascula`). |
| `backend/app/cli/servidor_local.py` | Arranca la API (5182) y el frontend (5180) y los cierra juntos (specs 0042 y 0091). |
| `abrir_dashboard.py` | Arranca `backend/app/cli/servidor_local.py --abrir`. |
| `docs/openapi-v1.json` | OpenAPI que genera la API. Se reescribe con `comprobar.py contrato actualizar`. |
| `backend/app/api/vendor/swagger-ui/` | Swagger UI 5.17.14 del paquete oficial de npm (`swagger-ui-bundle.js`, `swagger-ui.css`, licencia y `README.md` con su integridad y SHA-256). Solo lo usa `/api/v1/docs`; no entra en el dashboard. `.gitattributes` lo deja sin cambiar los finales de línea, para que su SHA-256 siga valiendo. |
| `ui/articulos.js` | Pestaña Artículos (spec 0065): `articulos()`, `diasQueEncajan()` y `articuloVista()`, que pone en cada bloque «fechas» los días del calendario cuyo título encaja. Sin DOM. |
| `.env.example` | Ejemplo de `GARMIN_DB_URL`. La cadena real va en `.env`, ignorado por git. |

Hasta la spec 0041 los datos pasaban por ficheros en `data/` y una PostgreSQL en Docker (spec 0031); después vivieron en una base remota, elegible desde la 0088. Desde la 0091 solo existe el PostgreSQL local (ver §1.1). No se copian datos entre bases: lo que falte se vuelve a sincronizar desde Garmin.

### 2.8 Otros

| Fichero | Descripción |
|---|---|
| `.gitignore` | Excluye `.venv/`, `.garmin_tokens/`, `data/`, logs, `.claude/settings.local.json`, `.env`, las claves (`*.der`, `*.pem`, `*.keystore`, `*.jks`) y lo que genera el frontend. Los scripts de `scripts/entrenamientos/` y `scripts/material/` sí están versionados. También la caché de las extensiones de Spec Kit (`.specify/extensions/.cache/`, spec 0080) y la del catálogo de integraciones (`.specify/integrations/.cache/`, spec 0082). |
| `README.md` | Instalación, uso diario, estructura y advertencias de privacidad, para personas. |
| `docs/generar.py` | Genera `docs/ingenieria-inversa.html` desde el repositorio (spec 0024): mapa de ficheros de git, historial, criterios con su veredicto y auditoría del SDD. Determinista: con el mismo repositorio da el mismo fichero. `comprobar.py docs` lo regenera y lo compara. Desde la spec 0036 añade la sección «Histórico de cambios en git» (commits con hash, fecha, título, specs y tamaño; sin autor) hasta una referencia determinista: el generador usa `HEAD` y `comprobar.py docs` usa `ref_historico()` (HEAD si el HTML tiene cambios sin subir; si no, el anterior al último commit que lo tocó), así la comprobación no falla tras cada commit. La auditoría busca el código también en `ui/*.js` y reconoce «specs NNNN y NNNN» en los commits. Desde la spec 0076 reconoce las specs de Spec Kit (`**Estado**:`, `plan.md` y `tasks.md`; sus criterios son los `SC-`) y describe solos los ficheros de serie de `.specify/` (los que cambia el proyecto van en `docs/fuente/ficheros.json`). |
| `docs/fuente/` | Lo que escribe a mano el documento: `cuerpo.html` (texto), `diagramas.svg` (diagramas), `ficheros.json` (descripción de cada fichero), `historial.json` (resumen de cada spec), `reglas.json` y `pestanas.json`. |
| `docs/criterios.md` | Registro vivo: el veredicto y la prueba de cada criterio de cada spec cerrada (spec 0024). Cada spec nueva añade los suyos al cerrar. |
| `docs/ingenieria-inversa.html` | Este documento en versión visual (spec 0022): un único HTML sin recursos externos, con tema claro/oscuro, índice, cinco diagramas (ciclo diario, flujo de datos, plan, comprobaciones y SDD), mapa de todos los ficheros de git y la **auditoría del SDD** (cada spec cruzada con su changelog, commit, documentación y una prueba en el código). Se genera con `python docs/generar.py` (spec 0024): no se edita a mano. Al cerrar cada spec se regenera, y `comprobar.py specs` falla si no coincide con el código. |
| `CLAUDE.md` | Memoria técnica de Claude, de una pantalla (spec 0079): qué es la app, stack, cómo se arranca y se prueba, convenciones y dónde viven las reglas de producto (la constitución) y el estado del producto (`specs/README.md`). Desde la spec 0082, el rol de Claude Code (implementar y verificar, con spec y plan aprobados) y la referencia a `AGENTS.md`. Lo que antes tenía (objetivo, rutina manual, lo que no se toca sin preguntar, entorno) está en la constitución; la tabla de reglas, en la fila de `.claude/rules/`. |
| `AGENTS.md` | Contrato común de los agentes (spec 0082 y 0084) y entrada de Codex: qué leer y qué manda (la constitución por encima de todo; las reglas de `.claude/rules/` valen para los dos), roles (Codex analiza, especifica y planifica sin implementar; Claude Code implementa, verifica y cierra; el usuario aprueba), proceso SDD único, transferencia manual mediante `handoff.md` y `comprobar.py transferencia`, desde la spec 0086 el ciclo de auditoría independiente de Codex en solo lectura con `audit.md` y `comprobar.py auditoria`, Git y privacidad por referencia a sus reglas, qué controles son técnicos (hooks de Git y comprobaciones comunes; el bloqueo de `.claude/hooks/` es solo de Claude) y cómo contar lo verificado. No copia la constitución ni los requisitos. |
| `.agents/skills/` | Skills de Spec Kit para Codex (spec 0082), generados por `specify integration install codex --script ps`: los nueve `speckit-*` (Codex usa `$speckit-specify`, `clarify`, `plan`, `tasks` y `analyze`; `implement` no es de su rol) y los cinco `speckit-git-*` de la extensión `git`, registrados para Codex con `specify integration use codex` y vuelta a `use claude` (en 1.4.6 una extensión solo se registra para la integración activa). No se editan a mano y no son skills propios del proyecto (principio III). |
| `.claude/skills/dashboard-al-dia/` | El único skill (spec 0046): trae el código, sincroniza Garmin, regenera, comprueba y abre el dashboard. Desde la spec 0073 lo hace ejecutando `dashboard_al_dia.py` y explicando su resumen. |
| `.claude/rules/` | Reglas por tema del proyecto: `privacidad.md` y `sdd.md` (siempre), `python.md` (los `.py` de la raíz por nombre y `scripts/**/*.py`), `plan.md` (`plan.py`), `interfaz.md` (`ui/**` y `frontend/`), `resumen.md` (`resumen.py`), `lanzadores.md` (los `.bat` por nombre) `peso.md` (siempre, spec 0061: cómo se apunta el peso o la báscula con `datos.py bascula`) `coherencia.md` (siempre, spec 0063: un solo sitio para cada dato y comprobación tras cada cambio) `revision-media.md` (siempre, spec 0066: cómo se revisa el objetivo de la media cuando se pide), `revision-pestanas.md` (siempre, spec 0071: «revisa todas las pestañas», con cruces fijos y sin cambiar nada) `pasar-a-main.md` (siempre, spec 0071: «pásalo», del commit a la PR mezclada, la carpeta principal al día, la etiqueta y el dashboard reiniciado) y `git.md` (siempre, spec 0078: rama por cambio desde `main` antes de tocar nada, commits con Conventional Commits, autorización para integrar, etiquetas `vAAAA.MM.DD-N` y sin comandos destructivos). Ver spec 0001. |
| `.githooks/` | Hooks de Git versionados (spec 0080), activos con `git config core.hooksPath .githooks` (configuración del repositorio, común a la carpeta principal y a las copias de trabajo): `pre-commit` (solo en una rama de cambio), `commit-msg` (`tipo(NNNN): descripción`, con el número de la rama; sin ámbito en las erratas; los `Merge …` pasan) y `pre-push` (nada a `main` ni `master`). Las expresiones están en `comun.sh`. En `sh` porque las copias de trabajo no tienen `.venv`. |
| `.claude/hooks/rama-del-cambio.sh` y `.claude/settings.json` | Bloqueo de Claude Code (spec 0080): hook `PreToolUse` de `Edit`, `Write` y `NotebookEdit`. Si el fichero está en un checkout de este repositorio (mismo `git-common-dir`) y no lo ignora git, exige que la rama de ese checkout sea de cambio (con `comun.sh`); si no, sale con 2 y Claude Code no escribe. Los ficheros de fuera (memoria, carpeta temporal) pasan. Se carga al abrir la sesión. |
| `specs/` | Una carpeta por cambio (`NNNN-nombre/`, 4 cifras). Desde la spec 0077, con Spec Kit (spec 0076): `spec.md` (historias, `FR-`, `SC-`, estado, datos sensibles, pendientes fuera de alcance y registro), `plan.md` y `tasks.md`, y lo que añadan `/speckit-plan` y `/speckit-checklist`. Las 0001–0076, con `spec.md` (SDD), `backlog.md` (con el estado de cada ítem) y `tareas.md` (con el ítem de backlog que resuelve cada tarea); su plantilla está en `specs/_plantilla/`. No hay backlog global. Proceso en `specs/README.md` y en la regla `sdd.md`. |
| `.specify/` | Spec Kit 1.4.6 (spec 0076), instalado con `specify init --integration claude --script ps` sin los skills (se usan los `/speckit-*` del usuario). Lo propio del proyecto: las plantillas en español de `templates/overrides/` (spec, plan, tasks y checklist; Spec Kit las usa antes que las suyas y una actualización no las pisa), la constitución en español de `memory/constitution.md` (las reglas de producto, que mandan sobre `CLAUDE.md` y las reglas desde la spec 0079, versión 2.1.0 desde la spec 0080, sin valores del plan ni personales) y la numeración de 4 cifras (`{0:0000}`) en `scripts/powershell/create-new-feature.ps1`. `feature.json` (la spec en curso) queda fuera de git por su `.gitignore`. `comprobar.py reglas` no mira sus scripts (son de terceros). Desde la spec 0080, la extensión `git` de Spec Kit (`extensions/git/`, `extensions.yml`, `extensions/.registry`): crea la rama al empezar `/speckit-specify` con el nombre exacto de `GIT_BRANCH_NAME` (sin él, su script bash crea `NNN-nombre`, que los hooks rechazan). Hasta la spec 0082 hacía commits automáticos tras specify, plan, tasks e implement; desde la 0082 están desactivados en `git-config.yml` porque sus scripts (bash, PowerShell y Python) hacen `git add .`, y los commits los hace el agente fichero a fichero. Sus cinco skills `speckit-git-*` están con los del usuario; su caché (`extensions/.cache/`), fuera de git. Desde la spec 0082 hay dos integraciones instaladas, `claude` (por defecto, la que da forma a las plantillas compartidas) y `codex` (`integrations/codex.manifest.json`, skills en `.agents/skills/`), y la constitución va por la 2.2.0, con el principio IX de colaboración entre agentes. `specify integration status` da ERROR desde antes por los skills de Claude que no están en el repositorio y por `create-new-feature.ps1`, ambos a propósito. |
| `CHANGELOG.md` | Registro de todos los cambios, con spec, ficheros, verificación y commit. |
| `.claude/launch.json` | Configuración para el panel de previsualización: `dashboard` (puerto 5180). |
| `.venv/` | Entorno virtual de Python. Python 3.14. |
| `sync.log` | Registro de `garmin_sync.py`, `garmin_details.py`. |
| `sync_output.log` | Salida de consola de `sincronizar.py`. |
| `data/` | Ficheros de antes de la spec 0041. Ya no se leen ni se escriben (borrarlos es 0041/B1). |

### 2.8b Conector MCP de producción (spec 0104)

| Fichero | Descripción |
|---|---|
| `app/mcp/route.js` | `https://garmin-claude.amplify.app/mcp`: comprueba el secreto `GARMIN_MCP_TOKEN` (503 si falta), rechaza `Origin` (403) y exige `Authorization: Bearer` igual al secreto, comparando los SHA-256 en tiempo constante (401). Cuerpo ≤ 64 KB; `GET` y `DELETE`, 405. Pasa el mensaje a `mcp.mjs` y cada lectura a la Lambda como GET con `x-notas: 1`, sin credenciales. |
| `app/_lib/mcp.mjs` | Protocolo MCP sin dependencias ni estado: `initialize` (versiones 2025-06-18, 2025-03-26 y 2024-11-05), `ping`, `tools/list` y `tools/call`; notificaciones, 202. Herramientas de solo lectura: `estado`, `vistas` (por pestaña; sin ella, la lista), `actividad`, `comparar`, `plan`, `peso`, `bascula`, `notas`, `comidas`, `seguimiento` y `recalculo`. Valida los argumentos antes de leer; errores con mensaje fijo y límite de 500 000 caracteres. |
| `app/_lib/mcp.test.mjs` | Pruebas con `node --test app/_lib/` (datos sintéticos, sin red). |
| `app/_lib/panel.mjs` | Invocar la Lambda privada del panel: `configurado()` e `invocarPanel(evento)` → `{status, headers, body}` (descomprimido) o `null`. Lo usan el puente `app/api/v1/[...path]/route.js` y el MCP. |

### 2.8c Acceso multiusuario (spec 0106, implementado sin abrir)

**El acceso real sigue siendo exclusivo de la cuenta propietaria**: el registro está cerrado en el proveedor
(`amplify.jsonc`) y en la base (`garmin.admision_cuenta`), las operaciones públicas están cerradas y la función
pública no existe hasta que se despliegue con autorización. Las migraciones están aplicadas solo en el entorno
`preview` de la rama; producción no se ha tocado.

- **Identidad**: el BFF (`app/_lib/auth.mjs`, `sesion.mjs`, `identidades.mjs`) valida la sesión del proveedor en
  servidor y obtiene la cuenta interna con `garmin.admitir_identidad` (rol `garmin_puente`, sin permiso sobre ninguna
  tabla): vínculo único del ID inmutable del proveedor, alta bajo interruptor y cupo, nunca por correo. A la Lambda
  le pasa el contrato privado v2 (`identidad`, `origen`, `request_id`); la Lambda lo vuelve a comprobar en la base y
  fija la identidad en una `ContextVar` (`app/domain/identidad.py`). En la nube no hay usuario por defecto.
- **Datos**: cada transacción asume `garmin_runtime` (sin BYPASSRLS) y fija `garmin.usuario` (`ConAmbito` en
  `connection.py`); políticas `USING`/`WITH CHECK` por usuario en todas las tablas, `user_id` inmutable, clave
  `(user_id, id)` en actividades. Migración `backend/db/migrations/0106_multiusuario.sql` (y su copia en
  `migrations/`), vuelta atrás `0106_deshacer.sql` solo antes de altas.
- **Despliegue de producción**: cada merge en `main` despliega solo el entorno `production` de Amplify (fuente,
  migraciones, compilación y despliegue); cada subida a una PR, su `preview`. Amplify guarda el SHA-256 de cada
  migración aplicada y para el despliegue si el fichero cambia, también por los finales de línea:
  `20261215170000_garmin.sql` se guarda con CRLF, como la aplicó producción desde Windows, y `.gitattributes` fija los
  de las demás (PR #110). Un cambio de esquema va siempre en una migración nueva.
- **Cerrar sesión**: botón «Cerrar sesión» en la cabecera (solo icono en pantallas estrechas), el lateral de escritorio
  y el menú «Más» del móvil, solo en la nube (`AppLayout.tsx`, PR #111).
- **Amplify sin roles propios**: allí todo conecta como `amplify_admin`, dueño de las tablas, que no puede crear
  roles ni hacer `SET ROLE`. La migración crea `garmin_runtime`/`garmin_puente` solo si puede, y las conexiones
  (`asumir_rol()` en `connection.py`, `transaccion()` en `app/_lib/base.mjs`) solo hacen `SET LOCAL ROLE` si el rol
  existe. La segunda barrera la pone `migrations/20261217170000_rls_forzada.sql`: RLS forzada al dueño en las tablas
  de datos (política `propias_dueno`): con `garmin.usuario` fijado, solo sus filas; sin él (migraciones, puente,
  administración), todas; con un valor no válido, ninguna. `garmin.aislamiento_base()` dice si protege de verdad (no
  lo hace si el rol tiene BYPASSRLS o es superusuario). En PostgreSQL local nada cambia. Prueba:
  `test_amplify_sin_roles_0106.py`.
- **Autorización**: lista positiva idéntica en `app/_lib/autorizacion.mjs` y `backend/app/api/security.py`;
  integraciones del propietario (sincronizar, PDF/IA, publicar, recálculo) también con `exigir_propietario`.
- **Panel vacío**: `estado_datos`/`estado_plan` en `/dashboard`, `/estado` y `/vistas` (`views: null`); `/plan` 404
  `sin_plan`; borrador propio (`/plan/borrador`, `plan_borradores.py`); `PanelVacio.tsx` y `PlanBorrador.tsx`.
  Sin plan o sin actividades, `/vistas` añade `parciales` (`hechas`, `actividad` y `peso`; `vistas_service.parciales`
  y `proyeccion_vistas.parciales`): Actividad, Peso y Seguimiento las pintan con `ConParciales` y un aviso; las fichas
  y la comparación salen de ellas (P6).
- **Cachés**: por cuenta y acotadas en `dashboard_cache.py` y en la lectura incremental; en la web, un 401 o «Salir»
  vacía las consultas y recarga.
- **Cuotas**: `app/_lib/cuotas.mjs` y `garmin.reservar_invocacion`/`reservar_intento`; topes en
  `admision_cuenta.limites`, fallo cerrado sin evidencia de coste; función pública de 15 s en `infra/template.yaml`
  (apagada).
- **Cuenta**: `GET/PATCH /cuenta`, `PUT /cuenta/privacidad` (permiso de salud), exportación paginada y eliminación en
  fases (`exportacion_cuenta.py`, `eliminacion_cuenta.py`, `app/_lib/cuenta.mjs`); página `CuentaPage.tsx`.

| Fichero | Descripción |
|---|---|
| `app/_lib/auth.mjs`, `sesion.mjs` | Rutas de autenticación del BFF y llamadas al proveedor |
| `app/_lib/identidades.mjs`, `base.mjs` | Puente de identidad (rol `garmin_puente`) y conexión del BFF |
| `app/_lib/autorizacion.mjs` | Lista positiva de operaciones |
| `app/_lib/cuotas.mjs`, `cuenta.mjs` | Reservas y ciclo de vida de la cuenta |
| `backend/app/domain/identidad.py` | Identidad de la petición y `exigir_propietario` |
| `backend/app/repositories/{identidades,cuentas,cuotas,plan_borradores}.py` | Repositorios 0106 |
| `backend/app/services/{cuenta_service,exportacion_cuenta,eliminacion_cuenta,plan_borrador_service}.py` | Servicios 0106 |
| `backend/db/migrations/0106_multiusuario.sql`, `0106_deshacer.sql` | Migración aditiva y vuelta atrás |

### 2.9 Aplicaciones retiradas (spec 0095)

Se retiraron las apps del móvil (web empaquetada y nativa), la app del reloj, el HTML autocontenido, los snapshots y el modo sin conexión de React. Las specs antiguas quedan como historia; `comprobar.py retirado` impide que vuelvan. La única interfaz es la web de React conectada a la API local.

---

## 3. Datos (esquema `garmin`, PostgreSQL local)

Las respuestas de Garmin se guardan completas en columnas `jsonb`. RLS activado en todas las tablas, sin políticas y sin permisos para la clave pública; Definición en `backend/db/schema.sql`.

**De quién es cada dato (spec 0057).** `users` (`id`, `username`), `roles` (`id`, `name`: `ROLE_USER` y `ROLE_RUNNER`) y `users_roles` (qué roles tiene cada usuario). Las ocho tablas de abajo (y `bascula`, spec 0060) tienen `user_id`, obligatorio y sin valor por defecto, y las claves de `diario`, `pesos`, `metricas` y `plan` empiezan por él. Todavía no hay inicio de sesión: `usuario_actual()` de `backend/app/repositories/connection.py` dice quién es (`GARMIN_USUARIO` del entorno o de `.env`; si no está, el único usuario que haya; con varios, se para) y los repositorios y las órdenes del backend filtran todas sus lecturas y escrituras por él. Una escritura nueva en estas tablas tiene que llevar `user_id`. Los roles se guardan, pero **nada los comprueba**. `python datos.py usuario` los muestra.

| Tabla | Una fila por | Contenido |
|---|---|---|
| `actividades` | actividad | `id`, `inicio`, `tipo`, `nombre`, distancia, duración, FC media, calorías, la respuesta de Garmin (`datos`, con `activityType.typeKey`) y `detalle` (`splits`, `hr_zones`, `exercise_sets`, `series`, `weather`). |
| `diario` | fecha y tipo | `stats` (pasos, calorías, estrés, Body Battery, FC en reposo), `sleep` (`dailySleepDTO`), `hrv` (`hrvSummary`) y `heart_rate`, `stress`, `body_battery`, `spo2`, `respiration`, `steps`, `training_readiness` (aún no se usan en el dashboard). |
| `pesos` | fecha y origen | `garmin` o `manual`; el manual manda sobre Garmin el mismo día. |
| `metricas` | nombre | `perfil` (peso en gramos, umbral de FC), `dispositivos`, `composicion`, `lactato` (`speed` en décimas de m/s, `heart_rate`, `power`), `vo2max`, `predicciones`, `material`, `estado_entrenamiento` y `equilibrio_carga` (spec 0055). |
| `bascula` | fecha | Mediciones de la báscula, apuntadas a mano con `datos.py bascula` (spec 0060): `peso` (kg), `puntuacion`, `grasa` (%), `grasa_perder` (kg), `agua` (%), `visceral`, `osea` (kg), `musculo` (kg), `proteina` (%), `basal` (kcal) y `edad`. Un campo sin medir queda nulo. |
| `cargas` | sincronización | Cuántos registros se guardaron, cuánto tardó y cuándo (`fecha`). La última sale en Hoy (spec 0052); `repositories/huella.py` también la mira. |
| `plan` y `plan_historial` | entrada del plan | Ver §6. |
| `notas` | nota | Las de la pestaña Notas (spec 0042): `fecha` y `texto`. Las lee y escribe la API local (`/api/v1/notas`). |
| `comidas` | apunte | La agenda de comidas de la pestaña Nutrición (spec 0064): `fecha`, `momento` (1 desayuno, 2 media mañana, 3 comida, 4 merienda, 5 cena, 6 otro) y `texto`. La lee y escribe `/api/v1/comidas` (`GET`, `POST`, `PATCH`, `DELETE`, con las mismas defensas que las notas y sin fechas futuras al crear). No forma parte de los datos generados. La pintan `cargarComidas()` y `pintarComidas()`. |

**PDF de entrenamientos (spec 0098).** Tres tablas más, con `user_id` y RLS: `importaciones_pdf` y `sesiones_pdf` (lo interpretado, 24 horas) y `publicaciones_pdf` (estado de cada creación en Garmin, 180 días; como mucho una no fallida por sesión). Lo caducado se borra al escribir. Hay que aplicar `backend/db/schema.sql` antes de usar la pestaña.

**Plan y Garmin (spec 0100).** Cuatro tablas con `user_id` y RLS: `plan_garmin_copia` (una fila por sesión descargada; lo que desaparece queda con `presente = false`), `plan_garmin_descargas` (frescura por intervalo), `plan_garmin_diferencias` (la comparación vigente y las anteriores) y `plan_garmin_operaciones` (estado, intento y resultado; solo una abierta por pareja, acción y dirección). `plan_sesiones` gana `cancelada_en`. No se guardan respuestas completas de Garmin.

**Sesiones del plan (spec 0099).** `plan_sesiones` (con `user_id` y RLS) guarda las sesiones publicadas y no sigue la caducidad de las tablas del PDF: solo se borran a los 180 días los intentos fallidos. La limpieza de `publicaciones_pdf` ya no borra las operaciones sin resolver.

> **Nota:** El cálculo del dashboard usa las fechas de `stats` como índice de días para construir `PL.health`.

---

### Pestaña Notas (`no`, spec 0042)

**Pie y botón de sincronizar.** El pie muestra «Volver a leer» (`?fresco=true`) y aparece el botón flotante «Sincronizar con Garmin» (`#sincro`, spec 0058): redondo, azul, abajo a la derecha y en todas las pestañas. Hace `POST /api/v1/sync`, se desactiva y gira mientras tanto, y al terminar vuelve a leer los datos sin recargar la página; el resumen sale 12 s en el globo `#sincmsg`. Si falla, el globo enseña el mensaje y la página se queda como estaba.

La web de React la pide a `/api/v1/notas`; no sale de datos generados. Hoy y próximos van primero y después los pasados. Sin la API, muestra un aviso. Para usarla se abre el dashboard con `abrir_dashboard.py`.

---

### Primera tarjeta de Hoy (spec 0043)

Con el entrenamiento de hoy hecho (`sesionHecha()`), `tarjetaHoy()` hace que enseñe la sesión de mañana, y debajo salen todas las actividades de hoy (`hechasDelDia()`, `textoHecha()`) con un enlace al plan de hoy. La regla está en `ui/plan.js`; el equivalente vigente está en `backend/app/domain/calculations/`.

---

### Hoy: de cuándo son los datos (spec 0052)

- **`PL.sync`:** la última fila de `garmin.cargas`, en hora local (`AAAA-MM-DDTHH:MM`) o nulo. `sincronizacionDatos()` de `ui/salud.js` da el texto y el aviso (no es de hoy, o faltan los datos del día); lo pinta `syncLinea()`.
- **Recuperación:** solo cuentan las señales con fecha de hoy (sueño, VFC, pulso en reposo y Body Battery al despertar). Sin ninguna, `recuperacionDatos()` devuelve `nivel` −1, estado `neutral` y «Sin datos de hoy». Con parte, `faltan` nombra las que no están. Cada dato lleva `fecha` y `fresca`; si no es de hoy se pinta su fecha.
- **Pasos y calorías:** `pasosDatos()` da `textoKcal` y `enCurso`, que solo dicen «hoy» si la fila es de hoy.
- **Qué hacer:** tarjeta de `hero()` con los pasos (`steps()`) de la sesión que enseña la tarjeta Hoy; `pasosSesion()` los pinta igual que en la ficha del día.

---

### Hoy: qué comer (spec 0053)

`comidaDeHoy()` de `ui/nutricion.js` (que usa `comidaDelDia()`) da el tipo de día de `nutDay()`, calorías, carbohidratos, proteína, grasa, el menú de ejemplo de ese tipo (`MENUS_NUT`: `hard`, `mid`, `easy`; cada uno con desayuno, media mañana —spec 0067—, comida y el resto), la línea de los días sin déficit y el aviso. La tarjeta «Qué comer hoy» de `hero()` es siempre la de hoy y enlaza a Nutrición con `irA()`.

**Coherencia de textos (spec 0070):** en Nutrición, el objetivo y el ritmo de peso del plan (`textos.objetivo.peso_plazo` y `peso_ritmo`) salen como «Plan: …» junto a la previsión que calcula `nutricionVista()` (fecha según Garmin y pérdida semanal). En la Agenda, el consejo del día siguiente no dice «Hoy toca» si hoy ya hay actividad (`agVerdict()` de `ui/agenda.js`).

---

### Nutrición: calendario de comidas (spec 0054)

`calendarioNutricion()` de `ui/nutricion.js` da los meses del plan de lunes a domingo, el detalle de cada día (`comidaDelDia()`, la misma de Hoy), la leyenda y el día elegido al abrir (hoy; si no está en el plan, el siguiente o el último). Lo pinta `pintarCalNu()`; el día y el mes elegidos están en `st.nd` y `st.nm`. Sustituye a las tarjetas «Hoy» y «Esta semana» de Nutrición.

---

### Zapatillas, estado de entrenamiento y técnica (spec 0055)

- **Sincronización:** `guardar_material_y_estado()` de `garmin_sync.py`, solo con consultas de lectura. `material()` guarda las zapatillas en uso (nombre, km, actividades y límite de Garmin); `entrenamiento()` busca el estado y el equilibrio de carga de hoy y, si faltan, de los 7 días anteriores, con el reloj principal. No se guarda ningún identificador. Lo que falla o llega vacío no sustituye a lo guardado.
- **Dashboard:** `PL.material`, `PL.estado` y `PL.equilibrio`. `zapatillasDatos()`, `estadoDatos()` y `equilibrioDatos()` de `ui/forma.js` calculan y traducen; `garminCards()` pinta las tres tarjetas al principio de Forma, cada una con su fecha. Aviso de zapatillas desde el 80 % del límite y otro al 100 %.
- **Traducciones:** un código que no esté en las tablas sale como «Sin traducción (código)». Solo `PRODUCTIVE`, `BALANCED` y `OPTIMAL` se han visto en respuestas reales; el resto de las tablas son los nombres habituales de Garmin, sin verificar. La tendencia de forma llega como número sin documentar: no se interpreta ni se enseña (spec 0070).
- **Técnica de carrera:** `avgStrideLength` (cm), `avgGroundContactTime` (ms), `avgVerticalOscillation` (cm) y `avgVerticalRatio` (%) de cada actividad, en la ficha (`kpisActividad()`).

---

### Peso: báscula y revisión de los lunes (spec 0060)

- **Datos:** el usuario dicta en el chat lo que marca la báscula; se apunta con `python datos.py bascula AAAA-MM-DD peso=… grasa=… …` (coma o punto; los campos que no se dan se conservan) y se regenera. No hay nada programado.
- **Pestaña Peso (`ps`, `renderPs`):** «Última medición» (fecha, número de mediciones y próxima revisión), una tarjeta por valor con ▲/▼ y la diferencia con la medición anterior que tenga ese valor, en `var(--ok)` si mejora y `var(--bad)` si empeora (metabolismo basal, neutro); «Evolución del peso» (peso y músculo) y «Grasa y agua», cada línea con su escala, desde dos mediciones; «Historial de la báscula», de la más nueva a la más antigua.
- **Peso en el resto del dashboard:** el peso de la báscula se guarda también en `pesos` como pesaje a mano, así que Nutrición y Forma lo usan.

---

### Frases que miran el calendario y fecha de referencia del Resumen (spec 0056)

- **Huecos:** `steps(p, wk, fecha, M)` de `ui/plan.js` llama a `pasosBase()` y rellena `{manana}`, `{miercoles}`, `{jueves}` y `{sabado}` con la etiqueta de ese día en `dayPlan()` (`huecosDelCalendario()`). Una frase del plan que anuncie otro día debe usar un hueco, no escribir la sesión a mano.
- **Resumen (`resumen.py`):** la semana de referencia es la de hoy; un domingo sin carrera ni tirada larga, la siguiente. Las prioridades solo incluyen el miércoles y la tirada si no han pasado. La próxima larga es la primera con fecha igual o posterior (`_fecha_larga()`: el día marcado como `l` en `dias` o el sábado). Objetivo de la media: `OBJETIVO_MEDIA` (2:10); meta de peso: `META_PESO` (69,5 kg), la misma de Nutrición.

---

### Km previstos de la semana (spec 0045)

En todas las pestañas son el total semanal del plan (`semanas[].km`), con `kmPlanSemana()` de `ui/plan.js`; el Resumen (`resumen.py`) ya usaba ese valor. Los km de cada sesión solo se muestran en su día. Fuera de las semanas del plan se suman los días.

---

## 4. Cálculo del dashboard (`dashboard_service.py`)

El cálculo está en `dashboard_service.construir()`: la API lo usa para responder en el momento. Ya no se genera ningún HTML ni app (spec 0095). Los pasos de abajo son los de `construir()`; las menciones a plantilla, móvil o escritura de ficheros son historia anterior a la 0089.

### 4.1 Forma de los datos de `PL`

**Objetos con nombre** (spec 0007). Se leen por nombre: `h.bb_despertar`, `s.kcal`.

| Lista | Campos de cada fila |
|---|---|
| `PL.health` | `fecha` · `sueno_h` (horas) · `sueno_pts` (puntuación) · `profundo_h` · `rem_h` · `vfc` (noche, ms) · `vfc_7d` · `vfc_estado` (`BALANCED`, `UNBALANCED`, `LOW`, `POOR`) · `vfc_baja` / `vfc_alta` (tu rango) · `fc_reposo` · `bb_despertar` · `bb_max` · `bb_min` · `estres` (medio) |
| `PL.stats` | `fecha` · `pasos` · `objetivo` · `kcal` (totales) · `kcal_activas` |
| `PL.weeks` | `n` nº de semana · `lunes` · `fase` · `km` · `larga` tirada larga en km · `clave` sesión clave · `cuestas` cuestas/fuerza · `carrera` (spec 0014) · `calidad`, opcional: km de la sesión del miércoles (spec 0048) |
| `PL.races` | `fecha` · `nombre` · `distancia` (texto, p. ej. `"10,5K"`) · `provisional` (1/0) (spec 0014) |
| `PL.lt` | `fecha` · `velocidad` (m/s) · `fc` · `potencia` (W) (spec 0015) |
| `PL.vo2` | `fecha` · `valor` (spec 0015) |
| `PL.pred` | `fecha` · `t5k` · `t10k` · `media` · `maraton`, en segundos (spec 0015) |
| `PL.weight.series` | `fecha` · `kg` (spec 0015), de la tabla `pesos`. |
| `PL.bascula` | `fecha` · `peso` · `puntuacion` · `grasa` · `grasa_perder` · `agua` · `visceral` · `osea` · `musculo` · `proteina` · `basal` · `edad` (spec 0060), de la tabla `bascula`, de la más antigua a la más nueva; `null` si no se midió. No va a la app nativa ni al reloj. |

**Ya no quedan listas por posición** en `PL` (specs 0007, 0014 y 0015). Un dato nuevo se añade como objeto con nombre.

| Otros bloques | Contenido |
|---|---|
| `PL.coach` | `vol`, `date`, `verdict`, `msg`, `msg_partes`, `good`, `watch`, `info`, `actions`, `kpi`, `days_since_run` |

---

## 5. Motor del Resumen (`resumen.py`)

`coach(rows, det, plan, today, lthr)` devuelve un diccionario. No pinta nada: el HTML lo renderiza `renderRs()`.

### 5.1 Qué calcula

| Bloque | Lógica |
|---|---|
| **Semana del plan** | `cur` = semana que contiene hoy; `plan4` = media de km de las próximas 4 semanas del plan; `next_long` = próxima semana con tirada larga. |
| **Volumen** | `km_week` (desde el lunes), `avg4` (28 días / 4), `km_prev` (media de hace 1–3 meses). Vigila si `avg4 < 70 %` o `< 90 %` del plan. |
| **Constancia** | Salidas a correr en 14 días: ≥5 bien, ≤3 aviso. |
| **Fuerza** | Sesiones de fuerza, HIIT, pilates, yoga o indoor cardio en 14 días: ≥2 bien, 0 aviso. |
| **Tirada larga** | Lo más largo en 21 días frente a la próxima larga del plan (aviso si faltan más de 3 km). |
| **Intensidad** | Tiempo en Z1–Z2 frente a total en 28 días. Aviso si `< 60 %`. |
| **Sueño** | Media de 14 días. Aviso si `< 6,5 h`. Info si faltan 3 o más noches de datos. |
| **VFC** | Estado del último día con dato. `BALANCED` = bien; cualquier otro = aviso. |
| **FC en reposo** | Media de 7 días frente a la de los 28 anteriores. Aviso si sube 3 ppm o más. |
| **VO2 máx** | Cambio en 8 semanas. |
| **Predicción de media** | Última predicción de Garmin. Compara con la de hace 90 días o anterior, igual que Forma (spec 0070). |
| **Última carrera** | Busca una carrera del plan en los últimos 10 días. Compara con la predicción de Garmin y comprueba si es el 10K más rápido. Si la FC media está por debajo del 85 % del umbral, avisa de un posible fallo del sensor. |
| **Peso** | Objetivo < 70 kg. Tendencia de 21 días. |
| **Prioridades** | Sesión clave, tirada larga, carrera y dos consejos derivados de los avisos de sueño, intensidad o volumen. |
| **Veredicto** | 0–1 avisos → «En buen camino». 2–3 → «Bien, con cosas que ajustar». 4 o más → «Toca reajustar». |

### 5.2 Salida

| Campo | Contenido |
|---|---|
| `verdict` | `[color, texto]` |
| `msg` | Párrafo de resumen en texto. |
| `msg_partes` | Las mismas frases de `msg`, por separado. El Resumen las pinta como lista: 3 a la vista y el resto en «Ver análisis completo» (spec 0030). |
| `good`, `watch`, `info` | Listas de `[icono, título, texto]`. |
| `actions` | Lista de `[icono, título, texto]` para la semana. |
| `kpi` | Seis tarjetas `[valor, etiqueta]`. |
| `vol` | 12 semanas: 8 reales + 4 del plan, `[lunes, km reales, km plan]`. |
| `days_since_run` | Días desde la última carrera. |

### 5.3 Umbrales que conviene conocer

- Volumen: `< 70 %` aviso · `< 90 %` info · si no, bien.
- Sueño: media `< 6,5 h` aviso.
- Intensidad: Z1–Z2 `< 60 %` aviso.
- Pulso en reposo: +3 ppm frente a la base aviso.
- Peso objetivo: `70 kg`.
- Predicción de media: 2 h (`HALF_GOAL_S`).

---

## 6. Plan de entrenamiento

Los **datos** del plan están en la base local, tabla `garmin.plan` (spec 0040; antes, en un fichero JSON del repositorio): una fila por día, semana, carrera, número de detalle y parte de textos (`seccion`, `clave`, `datos`). Se cambian con `plan.py`, sin tocar código; un disparador guarda el valor anterior en `garmin.plan_historial`. La conexión es la de §1.1. La **semana tipo** es lógica y sigue en `dayPlan()`.

### 6.1 Estructura del plan

| Sección | Qué es | Dentro del programa |
|---|---|---|
| `carreras` | Carreras, como objetos (spec 0014). Ej.: `{"fecha": "2027-04-04", "nombre": "Media Maratón de Madrid", "distancia": "21,1K", "provisional": 0}`. | `PLAN["races"]` / `PL.races` |
| `semanas` | Un objeto por semana (spec 0014), desde el lunes 16/11/2026 hasta la semana de la media. Campos en §4.1. | `PLAN["weeks"]` / `PL.weeks` |
| `detalle` | Por número de semana, pasos `[paso, texto]` de la sesión de calidad (calentamiento, series, ritmos, enfriamiento, «Ojo», «Garmin»). Las claves se guardan como texto y se convierten a número al cargar, porque `resumen.py` las busca por número. | `PLAN["detail"]` / `PL.detail` |
| `dias` | Sesión concreta de una fecha (`t`, `label`, `km`, `w`, `st`, `fv`), que sustituye a la de la semana tipo. `nota` es un comentario interno que no llega al calendario. | `PL.dias` |
| `textos` | Lo que dice cada sesión (spec 0013): `fuerza_casa` y `gimnasio` (`A`, `B`, `L`) como `[ejercicio, series]`; `carreras` (estrategia por nombre); `zara_km` (`[ritmo, acumulado, tramo]`); `sesiones` (17 bloques fijos de la ficha «Qué hacer», por nombre); `ritmos`, `ritmos_nota` y `claves` (tarjetas «Ritmos de referencia» y «Cuestas y bajadas» de la pestaña Plan, spec 0018); 17 plantillas más en `sesiones` y 6 `frases` con huecos `{km}`, `{rutina}`… que rellena `steps()` (spec 0019). | `PL.textos` → en el JS, `TX` y `TS` (= `TX.sesiones`) |

`training_plan.leer()` monta el plan a partir de las filas y comprueba que están las cinco secciones. Después, `comprobar.plan()` valida el formato de cada entrada (spec 0010), igual que antes de cada escritura:

| Sección | Errores (paran la generación) |
|---|---|
| `carreras` | Objeto (una lista en el formato antiguo da error); `fecha` válida; `nombre` no vacío; `distancia` en texto; `provisional` 0/1. |
| `semanas` | Objeto con los 8 campos y su tipo (una lista en el formato antiguo da error, sin arrastrarlo a las semanas siguientes); números consecutivos desde 0 (comparados con la semana anterior, para que un hueco se informe una vez); lunes que cae en lunes y a 7 días del anterior. |
| `detalle` | Clave de una semana existente; pasos `[texto, texto]`. |
| `dias` | Fecha válida; `t` en las claves de `COL`; `label` no vacío; `km` número; `w` semana existente; `st` pasos `[texto, texto]`; `fv` en `VARIANTES_FV`; `nota` texto. |
| `textos` | Las trece partes presentes (`objetivo`, `bloques`, `semana_tipo` y `sin_deficit` con su formato, spec 0063; también `ritmos`, `ritmos_nota` y `claves`, spec 0018, y `frases`, spec 0019); cada `TF.nombre` del código existe en `frases`; los huecos `{x}` están en `HUECOS` (spec 0019); pasos `[texto, texto]`; rutinas `A`, `B` y `L`; `zara_km` de tres textos; **cada `TS.nombre` que usa el código existe en `sesiones`** (se leen del código con una expresión regular, como `COL`). |

**Coherencia entre pestañas (spec 0063).** El objetivo de la media y la meta de peso (`textos.objetivo`), los bloques (`textos.bloques`), la semana tipo (`textos.semana_tipo`) y los periodos sin déficit (`textos.sin_deficit`) viven en el plan. `training_plan.resolver()` rellena en todo el plan los huecos `{objetivo_media}`, `{ritmo_media}`, `{peso_meta}` y `{peso_limite}`; lo usan `dashboard_service.py` y la comprobación. `nutDay()` quita el déficit a toda semana con una carrera de `carreras` y en esos periodos; `semanas[].fase` es la fase y los bloques se nombran como bloques; los meses del calendario (`MESES_PLAN`) y la previsión de peso salen de las semanas y la media; el Resumen titula la sesión clave con su día. `coherencia()` de `ui/plan.js` comprueba: carreras sin déficit, días que suman la semana, tirada larga, color de cada fase, bloques sin huecos y textos que nombran una carrera retirada u otro objetivo de media (kilómetros y días, desde la semana en curso). La pasan `comprobar.py coherencia` y cada generación (la enseña sin parar), y el dashboard del ordenador muestra un aviso desplegable. Además, la API avisa en la página si sus ficheros han cambiado desde que se abrió.

**Avisos** (no paran): campo desconocido en `dias`, `semanas` o `carreras`, y fecha fuera del rango de las semanas.

### 6.2 Semana tipo (`dayPlan()` en el front)

| Día | Sesión |
|---|---|
| Lunes | Funcional suave (spec 0048), tren superior o descanso según la semana |
| Martes | Rodaje fácil + rectas |
| Miércoles | Sesión de calidad del plan (la de `semana.clave` y su `detalle`), con los km de `semana.calidad` (spec 0048). Si va al club, su sesión se apunta en `dias`. |
| Jueves | Funcional de fuerza (A/B) o descanso |
| Viernes | De la semana 6 a la 18 sin carrera, rodaje corto (Pilates opcional); el resto, Pilates |
| Sábado | Tirada larga si la semana la tiene (si no, cycling/DIF o descanso); activación si el domingo hay carrera |
| Domingo | Carrera si hay una, descanso o libre |

Después de la semana tipo, `dayPlan()` aplica las **sesiones por fecha** de `dias` (en el plan) (sin su `nota`). Van después para que sustituyan a la semana tipo. Son las que más cambian; hay que revisarlas al cambiar de semana.

### 6.3 Tipos de día (`t`)

| `t` | Significado | Color | Icono |
|---|---|---|---|
| `q` | Calidad (series) | naranja | ⚡ |
| `e` | Rodaje | verde azulado | 🏃 |
| `l` | Tirada larga | índigo | 🛣️ |
| `r` | Carrera | rojo | 🏁 |
| `hx` | Funcional / clase | amarillo | 🔥 |
| `gym` | Fuerza en casa (A/B/L) | morado | 💪 |
| `px` | Pilates | rosa | 🧘 |
| `bk` | Cycling / DIF | verde | 🚴 |
| `x` | Libre (senderismo, bici, descanso) | azul cielo | 🥾 |
| `end` | Endurance (DIF) | rosa intenso | 🫀 |
| `str` | Fuerza | violeta | 🏋️ |
| `rest` | Descanso | gris | — |

### 6.4 Sesiones con detalle propio

`steps(p, wk)` decide qué «Qué hacer» muestra cada día:

1. Si el día tiene `st` (pasos a mano), usa esos.
2. Si es gimnasio, usa `textos.gimnasio[A|B|L]` (con versión «lite» en semanas de carrera).
3. Si es de calidad, usa `PLAN.detail[n]`. Los días sin detalle muestran la etiqueta.
4. Si es rodaje, añade ritmo, FC (Z2) y rectas según la semana.
5. Si es tirada larga, añade bloque final a ritmo de media o terreno, según el texto de `key`.
6. Si es carrera, usa `textos.carreras[nombre]`; la ficha de Zara añade la tabla `textos.zara_km`.
7. Los demás tipos (Pilates, cycling, libre, activación, regenerativo, clases DIF con `fv`, club pendiente, descanso) devuelven un bloque fijo de `textos.sesiones` (`TS.nombre`). Los que llevan datos (rodaje, tirada larga, gimnasio, funcional suave y completo, «Esta semana» de fuerza) usan plantillas: `TPL(TS.nombre, {km: …})` rellena los huecos y `FR(TF.nombre, {…})` las frases cortas (spec 0019). En `steps()` solo quedan las condiciones.

### 6.5 Constantes del front

| Constante | Uso |
|---|---|
| `T` | Nombre, icono y color de cada `typeKey` de Garmin. |
| `COL`, `ICO` | Color e icono de cada `t` del plan. |
| `TX`, `TS` | `PL.textos` y `PL.textos.sesiones`: los textos de las sesiones (antes `GYM`, `STR`, `ZARA` y `RACE` en el código; spec 0013). |
| `NUT` | Calorías y carbohidratos por tipo de día (`hard`, `mid`, `easy`). |
| `RACEWK` | Semanas con carrera (ajustan la nutrición). |

---

## 7. Front-end

*Histórico: describe la web anterior (Vanilla), retirada en la spec 0093; sus ficheros ya no existen y la actual está en §1.2.*

**La web anterior** (Vanilla) se retiró en la spec 0093: ya no existen `frontend/ensamblar.py`, `frontend/src/{app.js,pages,http,styles/dashboard.css,styles/mobile.css}` ni los componentes `.js` de `src/`. Siguen los `ui/*.js` como referencia de las pruebas de equivalencia (spec 0095; solo se borraron `ui/notas.js` y `ui/comidas.js`). Rendimiento: la web nueva es más lenta en un móvil modesto (`specs/0093-modernizacion-frontend/evidencias/rendimiento-final.md`). Esta §7 y la §8 se conservan solo como historia.

### 7.1 Estado y arranque

- Objeto `st`: `range` (30/90/0), `type`, `tab`, `q`, `sort`, `met`, `pm` (mes del calendario), `pd` (día seleccionado), `dm` (modo de gráfica de pasos), `agn` (días mostrados en la Agenda).
- Datos: `D` (actividades), `X` (detalle), `PL` (plan y métricas) y `VISTAS` (resultados calculados por el backend, `components/vistas.js`). Se leen de `<script type="application/json">`; la web conectada los pide a la API.
- Al cargar: tema, `renderChips()` y `setTab()`.

### 7.2 Pestañas

| `data-t` | Título | Función de render | Qué muestra |
|---|---|---|---|
| `hoy` | Hoy | `renderHoy` | Última sincronización; tarjetas de hoy, «Qué hacer», «Qué comer hoy», próxima carrera, semana; valoración de recuperación; «Cómo estás» (sueño, VFC, pulso y Body Battery en una franja `.rsg`); pasos y calorías de hoy (spec 0030). |
| `rs` | Resumen | `renderRs` | Veredicto, frases del entrenador en lista (`msg_partes`), KPI, avisos y consejos de `resumen.py`. |
| `ag` | Agenda | `renderAg` | Una tarjeta por día: plan, actividades, recuperación, valoración y resumen. |
| `rd` | Forma | `renderRd` | VO2, predicciones, umbral de lactato, pesos y, al final, «Recuperación y actividad diaria · 30 días» (`recHist()` con leyenda de sueño y `dailyHist()`; spec 0030). |
| `ls` | Actividad | `renderLs` | Lista filtrable por tipo y rango, de 20 en 20 con «Ver 20 más» (`st.lsn`, vuelve a 20 al buscar, ordenar o cambiar periodo, tipo o pestaña; spec 0029). Abre `openAct` (por `tocaAct`). **Comparar entrenamientos (spec 0081):** el botón `#cmpb` activa `st.cmp = {sel, aviso}`; en ese modo `tocaAct` marca (máximo dos, mismo tipo; las de otro deporte se atenúan y avisan) y `cmpBarra()` pinta la barra fija de abajo (`#cmpbar`) con los avisos de `avisoComparar()`; «Comparar» abre `openCmp()` en el panel `#dr` (tarjetas «Diferencias» y «Resumen»); `cmpResumen()` pinta el resumen después de las métricas, con «Reintentar» si falla; `cmpCopiar()` copia `textoParaClaude()` o lo enseña para copiarlo a mano; `closeAct()` vuelve al modo de selección vacío (`st.cmpAbierta`). Nada se guarda ni se envía. |
| `pl` | Plan | `renderPl` | Calendario (`renderCal`; los días cuyo título dice «club», según `esClub` de `ui/plan.js`, van en lila fuerte con la palabra CLUB, spec 0062), semanas y cumplimiento (`compliance`). |
| `ar` | Artículos | `renderAr` | Lista y lectura de `textos.articulos` (spec 0065): cada artículo con `id`, `titulo`, `fecha`, `resumen` y `bloques` (`apartado`, `parrafo`, `lista`, `tabla` y `fechas`, que usa `buscar` y `desde`). Los pinta `bloqueArticulo()`, siempre escapados; las tablas, como fichas. La parte `articulos` es opcional, `comprobar.py plan` valida su forma y `coherencia` revisa sus textos. |
| `nu` | Nutrición | `renderNu` | «Mi agenda de comidas» (spec 0064; solo en el dashboard del ordenador). Calendario de comidas (`pintarCalNu`), calorías y carbohidratos por tipo de día (`nutDay`), menús y reglas. |
| `ps` | Peso | `renderPs` | Báscula (spec 0060): última medición con diferencias, próxima revisión de los lunes, gráficas e historial. |
| `entrenamientos` | Entrenamientos | `EntrenamientosPage` (React) | Spec 0098: cargar el PDF del mes, ver sus sesiones (las series de miércoles, destacadas), corregir una y crearla y programarla en Garmin con confirmación. |

`setTab()` oculta las demás, muestra la elegida y llama a su render.

### 7.3 Componentes reutilizables

- **`bars(el, data, opts)`**: gráfico de barras en SVG. Las barras tienen tooltip. `components/mobile.js` la sustituye por su propia versión al ancho real: **un cambio de `bars()` hay que hacerlo en las dos**. Opciones `paso` (lista de pasos posibles del eje, p. ej. `[1,2,3]`: el eje sube al múltiplo siguiente con ≤ 4 intervalos y las marcas quedan redondas) y `tfmt` (texto de las marcas); la gráfica de sueño las usa para marcar horas enteras (spec 0017). Sin `paso`, 4 marcas en 0, ⅓, ⅔ y el máximo.
- **`line(el, xs, series, opts)`**: gráfico de líneas en SVG, con cursor y tooltip. Cada serie tiene su escala.
- **`openAct(id)`**: cajón lateral con el detalle de una actividad (vueltas, zonas, series, clima).
- **`openCmp()`**: el mismo cajón con la comparación de dos actividades (spec 0081).
- **`openSession(fecha)`**: cajón lateral con el plan del día.
- **`tipOn(e, html)`**: tooltip flotante.

### 7.4 Qué hace el front (spec 0089)

No calcula plan, kilómetros, forma, recuperación, nutrición, peso ni comparaciones con la API: los pinta desde `VISTAS`. Las funciones de `ui/*.js` que se nombran en este documento tienen su equivalente en `backend/app/domain/calculations/`, que es el que alimenta la página.

| Función | Qué hace |
|---|---|
| `ponerVistas(v)`, `DIAS` | Guarda las vistas y los días del plan por fecha. |
| `periodoAct()`, `comboAct()` | Elige el periodo, tipo y orden ya calculados de Actividad. |
| `comidaDe(fecha, hoy)`, `vistasDeHoy()` | Qué comida enseñar y si las vistas son de hoy. |
| `diaLargo`, `diaCorto`, `buscarActividades` | Fechas escritas y búsqueda por texto. |
| `fH`, `fT`, `fP`, `fD` | Formatos: horas, duración, ritmo y fecha. |
| `fN(v, d)` | Número con `d` decimales fijos y **coma** (`3,7`, `10,11`), sin separador de miles. Para todo decimal que se muestre (spec 0009). |
| `fR(v)` | Valor ya redondeado (VO2, peso, diferencias): solo cambia el punto por coma, sin fijar decimales, para que `4` siga siendo `4` y no `4,0`. |
| `wkOf(s)` | Lunes de la semana de una fecha. |

### 7.5 Lógica de la Agenda (`agVerdict`)

**Etiqueta:**

| Caso | Etiqueta |
|---|---|
| Fecha futura | Próximo |
| Hoy sin actividades | Pendiente |
| Sesión de calidad, rodaje, tirada o carrera hecha, con km dentro del 85–120 % | Cumplido |
| Más corto / más largo que el plan | Más corto (X de Y km) / Más largo |
| Sesión de calidad cambiada por otra actividad | Cambiado por … |
| Sesión no hecha | No hecho |
| Día de descanso con actividad | Extra en día de descanso |
| Actividad libre hecha | Actividad libre hecha |
| Día sin plan con actividad | Hecho |
| Cumplido pero con intensidad alta | Hecho, más intenso |

**Texto (`txt`):**
1. Qué se hizo, con distancia, tiempo y FC.
2. Límites de FC leídos del plan: se buscan textos como «< 130» o «por debajo de ~150» en la etiqueta y en `st`. Si la FC media supera el límite en más de 3 ppm, avisa. En días suaves avisa si el TE ≥ 3,5.
3. Recuperación: sueño, VFC y Body Battery. «Recuperación justa» o «bien recuperado».
4. Consejo para el día siguiente (solo ayer y hoy). Según la carga del día, sugiere llegar fresco, mantener la clase moderada o descansar.

Las fechas se calculan con `new Date(...)` en la zona horaria del navegador.

### 7.6 Diseño (spec 0008)

**Colores de estado.** Cuatro variables CSS con versión clara y oscura, definidas en `:root` y en los dos bloques del tema oscuro (`prefers-color-scheme` y `[data-theme="dark"]`):

| Variable | Claro | Oscuro | Significa |
|---|---|---|---|
| `--ok` | `#16a34a` | `#22c55e` | Cumplido, bien recuperado, mejora |
| `--warn` | `#d97706` | `#eab308` | Más intenso, más corto, atención |
| `--bad` | `#dc2626` | `#ef4444` | No hecho, rebaja, empeora |
| `--neutral` | `#94a3b8` | `#94a3b8` | Descanso, próximo, sin datos |

Todo color de **estado** usa estas variables (`var(--ok)`…). Para un fondo suave se usa `color-mix(in srgb, var(--ok) 12%, transparent)`, porque el sufijo de opacidad (`#16a34a1f`) no funciona con variables. Los colores de **tipo** (`T`, `COL`, tipos de día de nutrición, fases) y los de las **series de gráficas** (FC, zonas, peso) son fijos y no cambian con el tema.

**Portada de Hoy.** `hero(ver)` recibe la valoración de recuperación (`recovery()` devuelve `{ver, rest}`) y la coloca con zonas de rejilla:
- Escritorio: `"hoy car sem" / "rec rec rec"`.
- Móvil (≤ 860 px): `"hoy hoy" / "rec rec" / "car sem"`. La valoración se ve sin desplazar la página, y carrera y semana van compactas en una fila.

**Agenda.** Hoy es la primera tarjeta. Los dos días siguientes van debajo, en la franja «Próximos días» (`.agf`, una línea por día que abre su sesión). La recuperación de cada día es una sola línea de texto (`.agr`, separada con «·» por CSS). En móvil, `styles/mobile.css` reduce el relleno y la letra de las tarjetas. Cada semana va en un `<details class="agwk">` con la cabecera `.agw` (fechas y km) como `<summary>`: la actual y la anterior abiertas, las más antiguas plegadas (spec 0029).

**Decimales (spec 0009).** Todo decimal que se ve lleva coma: en el JavaScript con `fN`/`fR` (§7.4) y en `resumen.py` con `_n(x, d)`. La única excepción son las **coordenadas SVG** de `line()` (atributos `d`, `cx`, `cy`), que siguen con `toFixed` porque con coma el dibujo se rompe. Los datos (`PL`, el plan) siguen con punto.

**Pestañas.** Al cambiar de pestaña, la página vuelve arriba de golpe (`behavior:'instant'`), porque el desplazamiento suave no siempre termina mientras se repinta la pestaña.

---

## 8. Móvil de la web retirada (histórico)

- **Navbar superior (specs 0026, 0027 y 0028):** único menú del dashboard. `header.topbar` está fijo arriba (`position: sticky; top: 0`) en todos los anchos, con sombra al bajar (clase `sc`). Enlaces de `#tabs` solo con texto: Hoy, Resumen, Agenda, Forma (`rd`), Actividad (`ls`), Plan y Nutrición, con `aria-current="page"` en la activa (lo pone `setTab()`). Desde 1100 px (spec 0065), marca, enlaces y tema en una línea, con la activa subrayada (la línea secundaria de la marca se oculta por debajo de 1200 px). Por debajo de 1100 px los enlaces se ocultan y aparece el botón ☰ (`#navtg`): `navMenu(abrir)` pone la clase `open` en la cabecera y `aria-expanded`, y el menú se despliega en vertical; se cierra al elegir sección, con clic fuera, con Escape o con ☰ (que pasa a ✕). Sin iconos ni barra inferior. `#rng` y `#chips` van en la fila `.sub` bajo la barra, solo en Actividad. El CSS está ahora en `frontend/`.
- **Barra inferior:** retirada en la spec 0027; el único menú es el navbar superior.
- **Botón de tema (spec 0030):** iconos SVG de medio círculo (automático), sol (claro) y luna (oscuro); guarda la elección en `localStorage`. El gris secundario `--mut` es `#4b5563` en claro y `#a8b3c2` en oscuro (contraste ≥ 4,5:1 sobre las tarjetas).
- **Tablas:** `wrapTables()` las envuelve para que se desplacen en horizontal.
- **Gráficos:** `chartW()` y `bars`/`line` usan el ancho real del contenedor. Sustituyen a las del dashboard, así que admiten las mismas opciones (`paso` y `tfmt` en `bars`, spec 0017).
- **Calendario:** `fixCalendar()`.
- **Cajón:** `drawerOpen()` y `endTouch()` gestionan el gesto de cerrar.
- **Tema:** `syncThemeColor()` actualiza el color de la barra del navegador.
- **Densidad (spec 0008):** `mobile.css` compacta las tarjetas de carrera y semana de la portada y las tarjetas de la Agenda. Va después del CSS del dashboard y usa `!important` en el relleno, así que los ajustes de tamaño para móvil se hacen aquí, no en el generador retirado.

---

## 9. Lanzadores y tareas

### 9.1 Tarea programada

No hay ninguna. La tarea `GarminDailySync` (07:00) se eliminó: todo el proceso es manual. `sincronizar.py` se conserva por si algún día se quiere programar de nuevo en el Programador de tareas de Windows.

### 9.2 `sincronizar.py`

1. `garmin_sync.py` → `sync_output.log`.
2. `garmin_details.py` → `sync_output.log`.

Los scripts escriben su propio registro en `sync.log` con `logging`. La salida de consola va a otro fichero para evitar el `PermissionError` que bloqueaba `sync.log`.

### 9.3 `actualizar_dashboard.py`

Los mismos dos pasos con mensajes en pantalla ([1/2] y [2/2]) y pausa si hay error. No genera HTML ni compila apps (spec 0095). Desde la spec 0108 son Python (`lanzador.py` tiene lo común) y se vuelven a lanzar con el Python de `.venv`.

### 9.4 `dashboard_al_dia.py` (spec 0073, reducida en la 0095)

Ejecuta `garmin_sync.py` y `garmin_details.py` sin argumentos (nunca `--borrar-eliminadas`) con el mismo Python y enseña la salida en directo. Ya no trae código, no genera nada, no compila apps ni abre el navegador. Sale con 0 si todo va bien y con 1 si algo falla.

---

## 10. Puntos frágiles y deuda técnica

- **Referencia JavaScript conservada (specs 0089 y 0095):** la página pinta los cálculos de `backend/app/domain/calculations/`, y `ui/*.js` se conserva solo como referencia (oráculo) de las pruebas de equivalencia de `backend/tests/` (spec 0095). `comprobar.py coherencia` ya usa el dominio Python. Ninguna app ni comprobación operativa depende de `ui/*.js`.

1. **Índices posicionales:** resuelto. Todos los bloques de `PL` son objetos con nombre (specs 0007, 0014 y 0015). El riesgo que queda es desestructurar un objeto como si fuera una lista (en Python, `a, b = fila` coge los nombres sin dar error); ver la regla `plan.md`.
2. **Parte del plan sigue en el código.** Los datos están en la base, pero la semana tipo (`dayPlan()`) y las condiciones de qué texto toca cada día siguen en `steps()`. Todos los textos, también los que llevan datos, están en `textos` (en el plan) (specs 0013, 0018 y 0019). El plan se valida en formato (spec 0010), pero no en contenido: un ritmo o un nombre de sesión equivocados no se detectan.
3. **Duplicación:** `textos` (en el plan) y `steps()` tienen los textos de sesión; `resumen.py` tiene textos parecidos. Un cambio de plan puede dejar uno desactualizado.
4. **Fechas con zona horaria:** la Agenda y `dayPlan()` usan `new Date("YYYY-MM-DD")` en el navegador.
5. **`fH` declarada dos veces** en el mismo `<script>` (corregido en la Agenda; si se vuelve a añadir, el dashboard deja de funcionar).
7. **Scripts de escritura en Garmin.** Los de `scripts/entrenamientos/` tienen fechas y ritmos fijos; la protección `--ejecutar` evita lanzarlos por error, pero ejecutados con esa opción duplicarían entrenamientos o borrarían por ID. `scripts/material/assign_novablast.py` tiene la misma protección (spec 0021); ejecutado no duplica la zapatilla ni las asignaciones.
8. **`stats`, `sleep` y `hrv` deben tener las mismas fechas;** si falta un día en una carpeta, ese día se pierde en el índice de recuperación.
9. **Los logs de `sync.log` y `sync_output.log`** no rotan. Crecen sin límite.
10. **Tests limitados.** `comprobar.py` detecta HTML roto, specs mal cerradas y, desde la spec 0016, fallos al ejecutar la página (excepciones, pestañas vacías, `undefined`/`NaN`, scroll horizontal en móvil). Desde la spec 0020 revisa también el tema oscuro y que cada gráfica se dibuje, que cada `.py`/`.bat` esté en su regla y que los scripts de entrenamientos envíen lo mismo (con un Garmin falso). No comprueba el aspecto visual ni cada día del calendario: eso sigue siendo a mano en el navegador.

---

## 11. Cómo reproducir un ciclo completo

```powershell
# 1. Primera vez: tokens de Garmin (pide email, contraseña y MFA)
.\.venv\Scripts\python.exe backend\app\cli\garmin_login.py

# 2. Descargar datos e información de actividades
.\.venv\Scripts\python.exe backend\app\cli\garmin_sync.py
.\.venv\Scripts\python.exe backend\app\cli\garmin_details.py

# 3. Compilar la web
.\.venv\Scripts\python.exe frontend\montaje.py dist

# 4. Ver en local (sin caché)
.\.venv\Scripts\python.exe frontend\serve.py 5180 .
```

O, en la práctica, doble clic en **actualizar_dashboard.py** o `.\.venv\Scripts\python.exe backend\app\cli\dashboard_al_dia.py`.

---

## 12. Mantenimiento de este documento

- Cada cambio de código, plan o regla del entrenador se refleja aquí en la misma sesión.
- Si se añade una pestaña, un campo a `PL` o una tarea programada, actualizar las secciones 2, 4, 6 o 7 según corresponda.
- Si se añade un fichero al proyecto, añadirlo al inventario de §2.
- Si el cambio afecta a la arquitectura, cambiar sus fuentes en `docs/fuente/` y ejecutar `python docs/generar.py` (spec 0024). Al cerrar una spec: sus criterios con veredicto en `docs/criterios.md`, su resumen en `docs/fuente/historial.json` y regenerar.
- Si es un `.py` o un `.bat` en la raíz, añadirlo también a `paths:` de su regla (`python.md` o `lanzadores.md`). Las reglas listan los ficheros por nombre para no aplicarse a `.venv` (spec 0011); un fichero nuevo sin añadir se quedaría sin su regla.
- Revisar las fechas de `dias` (en el plan) cada semana.
- Si se añade un script a `scripts/entrenamientos/`, añadirlo a su README y a la tabla de §2.2. Debe usar `garmin_comun.py`; si cambia una pieza común (ruta de los tokens, formato del ritmo), se cambia solo en ese módulo.
