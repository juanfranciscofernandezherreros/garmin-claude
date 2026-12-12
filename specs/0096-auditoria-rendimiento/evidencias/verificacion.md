# Verificación por tarea — 0096

Registro de lo realmente ejecutado. Sin rutas privadas, secretos ni datos personales. El intérprete es el `.venv` del proyecto.

## T001 — Recepción (2026-12-10, Claude Code)

Commit de partida: `c72a53c` (rama `chore/0096-auditoria-rendimiento`, 7 commits sobre `origin/main` en `3d083df`).

| Comprobación | Resultado |
|---|---|
| `git status` / rama | Limpia; `chore/0096-auditoria-rendimiento`. |
| Aprobaciones | Spec y plan aprobados por el propietario el 2026-12-10 (registro de `spec.md` y estado de `plan.md`). |
| `core.hooksPath` | Valía la ruta absoluta de los hooks de la carpeta principal (configuración de la copia de trabajo). Con permiso expreso del propietario: `git config --worktree core.hooksPath .githooks`. |
| Hooks | `.githooks/{pre-commit,commit-msg,pre-push}` presentes e idénticos a los de la carpeta principal. |
| `comprobar.py git` | OK (antes de la corrección: 1 error por `core.hooksPath`). |
| Spec Kit: `check-prerequisites.ps1 -Json -RequireTasks -IncludeTasks` con `SPECIFY_FEATURE_DIRECTORY` | Reconoce la carpeta 0096 con `research.md`, `data-model.md`, `quickstart.md` y `tasks.md`. No recrea rama ni documentos. |
| `comprobar.py specs` | specs y reglas OK; `docs` con 1 error (HTML sin regenerar), que se resuelve en T038. |
| Coherencia documental | 42 tareas; FR-001–FR-014 y SC-001–SC-008 citados en `tasks.md`. No se ha lanzado `/speckit-analyze`: vale el análisis estático de `analysis.md` más este recuento. |
| Handoff | No existe `handoff.md`: la planificación se hizo en remoto y el propietario encarga la implementación en el chat. `comprobar.py transferencia` no aplica. |

Entorno observado: Node 26 (el plan citaba Node 24; `package.json` pide `>=24`) y PostgreSQL 19.0.

## T002 — Inventario (2026-12-10)

23 operaciones de `docs/openapi-v1.json` y las 10 pestañas de `tabs.ts`, volcadas en `research.md` («Inventario verificado»). Sin discrepancias con la matriz M1. Sin acceso a datos.

## T003 — Metodología (2026-12-10)

`evidencias/metodologia.md`: cada escenario tiene unidad, muestra, método, condición de fin y timeout. No cambia el alcance ni el plan aprobados.

## T004 y T005 — Guardas y base desechable (2026-12-10)

Comando: `.\.venv\Scripts\python.exe -B -m unittest backend.tests.performance.auditoria.test_aislamiento` (con `PYTHONPATH` = raíz y `backend`). Resultado: 11 pruebas, OK.

Cubren: cadena ausente, host externo, puerto 5432 y del dashboard, otro puerto u otra base; puerto ocupado; entorno sin cadenas ni tokens heredados; bloqueo de `.env`, `.garmin_tokens`, `data/`, red externa y puerto 5432; sin programas no arranca nada; fallo de arranque sin conexión y con limpieza; instancia real con marca comprobada, marca ajena rechazada y carpeta y puerto liberados, también tras una excepción.

Límite: el vigilante es el gancho de auditoría de Python y cubre los procesos Python del harness; el navegador se restringe aparte (T020).

## T006 y T007 — Datos sintéticos (2026-12-10)

`unittest backend.tests.performance.auditoria.test_fixtures`: 5 pruebas, OK (determinismo por semilla y fecha, cardinalidades, coherencia, carga repetible, aislamiento del otro usuario, plan válido, base vacía con el error previsto).

Los cinco tamaños se han preparado en una instancia desechable; manifiestos con hash y filas por tabla en `evidencias/fixtures-manifiesto.json`. Limitación: las series diarias tienen una muestra cada 15 minutos, menos densas que las de un reloj real, y el detalle de cada actividad lleva 300 puntos de tres métricas.

## T008 y T009 — Estadística y formato (2026-12-10)

`unittest backend.tests.performance.auditoria.test_medidas`: 11 pruebas, OK (percentiles conocidos, sin p95 con menos de 20 muestras ni p99 con menos de 200, fallos y *timeouts* aparte, valores imposibles rechazados, no disponible ≠ 0, sin cadenas ni rutas ni nombres del equipo en las evidencias, comparación solo entre condiciones iguales). Memoria (RSS) por la API de Windows; fuera de Windows queda como no disponible.

## T010 — Orden de la auditoría (2026-12-10)

`python -m backend.tests.performance.auditoria`: `--help` → 0; `--perfil smoke` → 0 (100 actividades en instancia propia, limpiada); perfil no válido → 2; capa sin implementar → 2 sin medir; fallo provocado en la instancia → 1.

## T011 — Arranque medido desde fuera (2026-12-10)

`arranque.py`, `servicios.py`, `hijo.py` y `frontend/tests/performance/{comun,visible}.cjs`. `unittest backend.tests.performance.auditoria.test_arranque`: 4 pruebas, OK (puertos libres; 5180 o 5182 ocupados abortan; sin lanzar procesos; un proceso que muere al arrancar se cierra). Dependencias de la web instaladas antes con `npm ci` (303 paquetes del lock), fuera de la medición.

Dos fallos del harness corregidos antes de medir: el servidor web hijo no arrancaba y el puerto tardaba en soltarse entre repeticiones. Los procesos hijos llevan el vigilante activo, cuyo sobrecoste está incluido en los tiempos.

## T012 — Línea base del arranque (2026-12-10)

`--perfil base --capa arranque`, dos sesiones (`arranque.json` y `arranque-repeticion.json`), n=5 por escenario, sin fallos. Total p50: frío 10,2 s y 10,2 s; reapertura 3,4 s y 3,9 s. La diferencia en reapertura (14 %) coincide con más carga del equipo en la segunda sesión (CPU ocupada 48 % y 66 % al empezar: había otros programas del usuario trabajando). `dcl` (~0,1 s) no es el contenido visible (1,5–2 s), que está dominado por la primera petición del dashboard.

## T013 — Reproducción documentada (2026-12-10)

`quickstart.md` con los comandos comprobados. La segunda sesión se lanzó con el mismo comando documentado y `medidas.comparar` la da por comparable en los dos escenarios.

## T014 — API por dentro y por HTTP (2026-12-10)

`--perfil base --capa api` (500 actividades): todas las lecturas de M1 en ASGI y HTTP, escrituras representativas en la base desechable, 409 por versión obsoleta, 422 y 404 de la comparación. 72 escenarios, 0 con fallos. La CPU de HTTP es la del servidor; la de ASGI, la del proceso de pruebas. `POST /sync` queda para T027–T029.

## T015 — Consultas SQL (2026-12-10)

`unittest …test_sql`: 3 pruebas, OK (consulta conocida contada, filas y tiempo; EXPLAIN rechaza escrituras; el instrumento se quita al salir). `--capa sql` → `sql.json`: 8 operaciones con conexiones, consultas, filas, volumen aproximado y planes de las lecturas. No se toca esquema, índices ni SQL.

## T016 — Perfil por fases (2026-12-10)

`--capa perfiles` → `perfiles.json`: 13 fases exclusivas con pared, CPU y pico de memoria de Python, prueba aislada del coste de conexión (con y sin TLS) y cProfile aparte (sobrecoste medido: ~24 %). La CPU de Windows va en saltos de 15,6 ms. La serialización interna de FastAPI no se aísla sin tocar producción: queda declarado.

## T017 — Caché (2026-12-10)

`unittest …test_cache`: 8 pruebas, OK: 200 repetido, 304, `fresco`, cambio de día, insertar/actualizar/borrar, escrituras de la API, vistas sin 304 y 6 peticiones a la vez con la misma versión. Límite observado (no es un camino de la aplicación): un UPDATE a mano que no toque `actualizado` no invalida la caché.

## T018 — Matriz de backend y SQL (2026-12-10)

Incluye base vacía (503 `sin_datos`, listas vacías), sin datos opcionales ni detalle, y base apagada (503 en ~2 s, sin recurrir a otra y sin cadena de conexión en la respuesta). Dos sesiones (`backend.json` y `backend-repeticion.json`): en los escenarios de n=50 la diferencia de p50 está casi siempre por debajo del 10 % (`notas`, 27 %); en los de n=5 llega al 33 %. Equipo con otra carga (CPU ~50 % ocupada).

## T019 — Instrumentación web existente (2026-12-10)

Leídos `benchmark.cjs`, `tests/lib/navegador.cjs`, `servidor_fixtures.py` y las pruebas e2e. Ejecutado `servidor_fixtures.py 5280`: falla con `AttributeError`, así que el benchmark histórico no corre (pendiente 0096/P10). Diseño de reutilización en `research.md`.

## T020 — Modos fixtures y conectado (2026-12-10)

`auditoria.cjs`, `web.py`, `fixtures_web.py`. `unittest …test_web`: el modo conectado se niega sin marca y contra un servidor ajeno en 5182 sin escribir nada; el navegador no resuelve nombres externos. Contexto nuevo por muestra, sin perfil del usuario.

## T021 — Diez pestañas, tres tamaños y dos temas (2026-12-10)

Pasada de una muestra de las 60 combinaciones en cada modo y de las 10 con CPU ×4: 0 fallos. Cada final exige pestaña activa, contenido, sin error y gráfica en Resumen y Forma. Interacciones: detalle en Agenda; filtro y detalle en Actividad; cambio de mes en Plan y Nutrición; el resto no tiene una representativa. Corregido un final prematuro que daba navegaciones de pocos milisegundos.

## T022 — Métricas web (2026-12-10)

Bytes y peticiones (CDP Network, sin contar OPTIONS), LCP y CLS (PerformanceObserver; CLS como suma simple), memoria JS tras GC y elementos del DOM (CDP), y tamaño del paquete bruto y con gzip -9. CPU ×1 y ×4 en escenarios separados. La latencia de interacción es sintética, no INP.

## T023 — Pruebas del harness web (2026-12-10)

`unittest …test_web`: 6 pruebas, OK: medición válida con su esquema; base caída, sin datos, API apagada y tiempo agotado quedan como fallos sin muestras; pestaña inexistente rechazada. No se han probado respuestas con campos opcionales ausentes en la web (en la API sí, T018). Sin cambios en `frontend/src`.

## T024 — Matriz web (2026-12-10)

`--perfil base --capa web`: 60 combinaciones por modo con CPU ×1 y 10 con CPU ×4 (móvil claro), n=10, 0 fallos y sin desbordamiento horizontal en ninguna. `frontend-fixtures.json` y `frontend-conectado.json`. Repetición de Hoy, Forma y Actividad en escritorio con fixtures (`frontend-repeticion.json`): la carga difiere menos del 6 % en p50; las latencias de pocas decenas de ms, hasta un 20 %. La web conectada se mide con la caché de la API ya caliente: la primera carga tras arrancar está en `arranque.json`. No comparable con `referencia.json` (0093): su benchmark no arranca (0096/P10) y el método es distinto.

## T027 — Garmin falso (2026-12-10)

`sync.py`: sustituye el módulo `garminconnect` antes de importar los programas, tokens inventados en la instancia temporal, red externa bloqueada y `sync.log` sin tocar. Latencia simulada de 0,15 s por llamada (supuesto, no medida de Garmin); perfil representativo con las pausas del producto y acelerado sin ellas.

## T028 — Casos de sincronización (2026-12-10)

`unittest …test_sincronizacion`: 8 pruebas, OK: sin red ni Garmin real; solo lecturas; primera, repetir sin duplicar e incremental; las pausas se contabilizan; un fallo suelto deja un hueco que rellena la siguiente; un tiempo agotado en la lista de actividades se anota, no toca actividades y no se reintenta en la misma pasada (el programa termina como correcto); la API rechaza una segunda a la vez y corta con un mensaje fijo al pasar el límite.

## T029 — Medición de la sincronización (2026-12-10)

`--capa sync` → `sync.json`, 6 escenarios sin fallos. Representativo (30 actividades inventadas): primera 230 s (n=1), incremental 26 s y repetición 22 s (p50, n=3); latencia simulada y pausas suman más del 98 %. Trabajo propio: 0,2–1,7 s. No representa tiempos reales de Garmin.

## T025 — Orquestación por tamaños (2026-12-10)

`escala.py`: base cargada con ANALYZE fuera del cronómetro, API en proceso nuevo y web conectada (Hoy y Actividad) por tamaño, con el mismo método. Prueba previa con 100 actividades y una muestra: 14 escenarios sin fallos.

## T026 — Escala (2026-12-10)

`--perfil completo --capa escala` → `escala.json`: 100, 500, 2500 y 5000 completos, 0 fallos. **20000 no se ha ejecutado**: la guarda de memoria estimó 8 GB con 6,6 GB libres. La estimación es prudente: el pico visto del servidor es 1,17 GB con 5000 (unos 4,5 GB proyectados para 20000, sin contar navegador y harness). Repetición de 500 y 2500 (`escala-repeticion.json`): API dentro del 6 % en p50; la carga web con n=3 llega a variar un 49 %, así que sus cifras sueltas son orientativas.

## T030 — Consolidación (2026-12-10)

Recorridos los ficheros de `evidencias/` con un script: sin `scenario_id` duplicados y 0 métricas con fallos. Índice, variabilidad entre sesiones y huecos de cobertura en `indice.md`. Sin repetición guardada: SQL, perfiles y sincronización. Sin medir: 20000 actividades.

## T031 — Hipótesis (2026-12-10)

`informe-final.md`: cada veredicto cita fichero o `scenario_id`; la duplicación de datos entre `/dashboard` y `/vistas` queda como no concluyente.

## T032 — Presupuestos (2026-12-10)

Tabla en `informe-final.md` con estadístico, muestras, base y contraste con las referencias de FR-011 (50/500/800/50/100 ms). Propuesta, sin bloqueos en CI.

## T033 — Prioridades (2026-12-10)

Seis propuestas con ganancia, esfuerzo, riesgo y verificación, ligadas a P1 y P2; ninguna implementada. P1–P9 siguen abiertos; nuevos P10 y P11.

## T034 — Comprobaciones del proyecto (2026-12-10)

En la copia de trabajo, sin `.env` ni variables `GARMIN*`. `comprobar.py` con `coherencia ci/plan_ficticio.json`, `topologia`, `contrato`, `reglas`, `retirado` y `git`: todas OK (código 0). No ejecutada: `plan` (lee la base real).

## T035 — CI y web (2026-12-10)

`comprobar.py ci`: 18 de 19 obligatorias en OK; backend, 276 pruebas OK (incluye las de la auditoría, con PostgreSQL efímero). `docs` falla porque la documentación generada se regenera en T038. Opcionales omitidas por el propio script: `regresion` y `plan`.

`frontend/`: `typecheck`, `lint`, `test` (91 pruebas) y `build`, OK. `api:check` y `format:check` salen con código 1 **solo por los saltos de línea CRLF de esta copia** (`core.autocrlf=true`): con `prettier --end-of-line auto` pasa todo, y los tipos generados son idénticos al versionado ignorando CR. No se ha cambiado ningún fichero por ello.

Playwright y axe: `test:e2e` no arranca porque otro programa del equipo (el antivirus) ocupaba el puerto 5290. Ejecutado con una copia temporal de configuración y pruebas en el puerto 5390 (borrada después): 43 de 43 OK.

## T036 — Diez pestañas en navegador sintético (2026-12-10)

Revisión **automatizada**, no manual. Pruebas e2e: diez pestañas a 320, 375, 768 y 1280 px y en escritorio, claro y oscuro, con contenido, sin errores de consola y sin desbordamiento. La medición conectada (base inventada) añade 1440×900, 768×1024 y 375×812 en ambos temas: 0 errores y 0 desbordes. El dashboard del usuario no se ha abierto.

## T037 — Diff, privacidad y limpieza (2026-12-10)

`git diff --name-status origin/main...`: solo ficheros nuevos en `backend/tests/performance/auditoria/`, `frontend/tests/performance/` y `specs/0096-auditoria-rendimiento/`. Sin cambios en `backend/app`, `backend/db`, `frontend/src`, OpenAPI, dependencias ni `.env.example`. Búsqueda en evidencias e informe de rutas personales, correos, cadenas de conexión, tokens y contraseñas: ninguna. Sin procesos propios vivos, puertos 5180 y 5182 libres y sin carpetas temporales. Las guardas pasan dentro de las 276 pruebas.


## T038 — Documentación (2026-12-10)

Actualizados `ARQUITECTURA.md`, `CHANGELOG.md`, `docs/criterios.md` (SC-001 a SC-007; SC-008 depende de la auditoría y la aprobación), `docs/fuente/historial.json` y `docs/fuente/ficheros.json`. `python docs/generar.py` y `comprobar.py docs`: OK. El README no cambia: no cambia el uso del producto.

## T039 — Pendientes y estado (2026-12-10)

P1–P11 siguen `pendiente`; 0085/P1 no se toca. `comprobar.py specs`, `docs` y `git`: OK.

## T043 — Recepción y activación de la ampliación (2026-12-12)

Rama `chore/0096-auditoria-rendimiento`, avanzada por fast-forward a `origin` (b2e21cd). Copia oficial: `C:\Develop\garmin-claude\.claude\worktrees\cambios-rama-nueva-57fe6c`. Hooks: `core.hooksPath` = `.githooks`. Intérprete: `C:\Develop\garmin-claude\.venv\Scripts\python.exe` (la copia no tiene `.venv`). Un `audit.md` sin confirmar (informe de Codex) se confirmó en c6d372c por decisión del propietario. `comprobar.py transferencia handoff.md`: OK (aviso de ficheros posteriores al commit base, esperado). Sin suites ejecutadas.

## T044 — Mapa del bloque A (2026-12-12)

- **P10**: `comprobar._buscar_navegador` se retiró en la 0095; `frontend/tests/lib/servidor_fixtures.py` lo seguía llamando. Ahora tiene `buscar_navegador()` propio (rutas de Edge/Chrome, `PATH`, y `COMPROBAR_NAVEGADOR` con «ninguno»). `benchmark.cjs`, sus 5 muestras y el freno de CPU ×4 no cambian. Comando histórico: `node frontend/tests/performance/benchmark.cjs --json <fichero>`; solo se compara con 0093/0094 si las condiciones son equivalentes (si no, «no comparable»).
- **P27**: `medidas.py` pasa a formato 2 con `procedencia` (SHA completo, huella del medidor, árbol limpio, cambios en el medidor, reproducible, comando sanitizado). `Ejecucion(..., exigir_reproducible=True)` falla si hay cambios fuera del medidor; `comparar` rechaza ejecuciones sin procedencia, no reproducibles o con medidor distinto. Las evidencias de formato 1 no se reescriben ni se certifican (A-002).
- **P28**: `auditoria/compilacion.py` compila en una copia temporal de `frontend/` (entradas con sus fechas, `node_modules` enlazada); `arranque.montar` ya no borra `dist-react/.huella`. Preparación y borrado quedan fuera del cronómetro. Sin cambios de producción (`montaje.py` intacto).

## T057 — Punto de control del bloque A (2026-12-12)

Commits: P10 de7ac56, P27 dd4c22a, P28 (siguiente). Pruebas escritas y pasadas solo las de su módulo (`test_navegador`, `test_procedencia`, `test_medidas`, `test_compilacion`, `test_arranque`); la aceptación SC-009 (benchmark histórico con fixtures, repetición de selección, hashes antes/después) queda para la verificación global. T045–T056 siguen sin `[X]` y P10/P27/P28 sin marcar hechos.

## T058 — Mapa del bloque B (2026-12-12)

- **P12**: `connection.conectar()` sigue siendo el único punto de entrada (13 consumidores sin cambios: todos llaman `close()`). Nuevo `Conjunto` (sin dependencias nuevas): máximo 4 conexiones, espera 5 s con error claro, `ROLLBACK` al devolver (equivale al cierre sin COMMIT de `training_plan.cambiar`), descarte si el rollback falla, comprobación `SELECT 1` de las que llevan más de 30 s libres. Solo lo activa el ciclo de vida de la API (`lifespan` de `crear_app`, y solo con el dashboard real); las órdenes de consola, incluida la sincronización, siguen abriendo y cerrando la suya. `usuario_actual` se sigue leyendo en cada uso: nada de un usuario queda en la conexión. Contadores en `Conjunto.estadisticas` (sin DSN).
- **P13**: `HuellaDeCodigo` reutiliza el escaneo hasta 2 s. Latencia máxima de detección del aviso «reiniciar» tras un cambio, alta o baja de fichero: 2 s; una lectura `fresco=true` fuerza el escaneo. Sin watcher ni hilo. ETag, fecha y errores de la caché no cambian.
- **P14**: decisión provisional, **sin cambio de código**: la huella son una conexión y dos consultas (prueba `test_huella_una_conexion`); la consulta eran 6 ms y lo caro era abrir la conexión, que P12 elimina. No se introduce TTL ni cambio de esquema. Se reevalúa con el perfil residual de la verificación global; P14 sigue sin darse por hecho.

## T071 — Punto de control del bloque B (2026-12-12)

Commits: P12 07f69dc, P13 c081567, P14 (prueba de no necesidad, siguiente). Ejecutadas solo las pruebas de sus módulos y las de contrato/arquitectura que tocan `crear_app` y la caché (78, OK). SC-010 (medición de conexiones y escaneos con el harness) queda para la verificación global; T059–T070 sin `[X]`.

## T072 — Mapa del bloque C (2026-12-12)

- **P15** (T073–T076): del JSON de detalle de cada actividad solo lee `datos_garmin._detalle_de` cinco claves (`splits`, `hr_zones`, `weather`, `series`, `exercise_sets`). `leer_todo` ya no trae el resto: la consulta proyecta esas claves en PostgreSQL (`PROYECCION_DETALLE`), dentro de la misma transacción `REPEATABLE READ READ ONLY`, sin añadir claves ausentes ni tocar valores no objeto. Resultado idéntico para los cálculos: pruebas con ruido, vacíos, parciales y nulos (`test_detalle_proyectado`), una que comprueba que el código no lea ninguna clave fuera de la lista, y la integración contra PostgreSQL efímero (`DatosTest`, 8 OK). Sin truncar el histórico ni cambiar orden o fechas. No se proyecta `datos` (resumen de cada actividad): pendiente de decidir con el perfil residual. La medición de filas, bytes, CPU y RSS a 100–20000 queda en la verificación global (SC-011).
- **P16** (T077–T078, T080 parcial): inventario: la web recibe `details` ya procesado (`_detalle_de`) y las vistas lo usan para Actividad. Solo el repositorio: `leer_detalle_actividad(id)` da el detalle completo de una actividad del usuario activo (`NoExiste` si no existe o es de otro usuario o el id no es numérico; `None` si no tiene detalle). **No** se ha creado endpoint, ni cambiado `details` de `/dashboard`, ni el cliente: el contrato lo fija el bloque D (API por pestañas, P17/P18) y T079 (solicitud bajo demanda con caché, cancelación y respuesta obsoleta) se hará allí. P16 no está hecho.
- **P19** (T081–T084): **sin cambio de código**. Evidencia existente: ~600 ms de los 680 ms de `leer_todo` eran convertir JSON (`perfiles.json`) y P15 los reduce en origen. Las conversiones restantes (copia por JSON en `vistas_service.componer`, serialización Pydantic) no se tocan sin un cProfile a escala tras P15: el instrumento (`perfiles.py`) ya los mide por separado. T083 y T084 quedan pendientes de ese perfil.

## T085 — Punto de control del bloque C (2026-12-12)

Commit P15/P16 (repositorio): ver historial. Pruebas ejecutadas: `test_detalle_proyectado` (10) y `DatosTest` (8, PostgreSQL efímero). SC-011 queda para la verificación global; T073–T084 sin `[X]` y P15, P16 y P19 sin dar por hechos.

## T086 — Mapa del bloque D (2026-12-12)

- **P17-A, matriz de consumidores** (T087): de los datos de `/dashboard` la web solo lee tres cosas, todas en `AppLayout`: `capabilities.sincronizar`, `capabilities.reiniciar` y el número de actividades (más `generated_at` y el estado de error). Todas las pestañas leen de `/vistas`. Antes se bajaban y parseaban `data`, `details` y `plan` (2,9 MB medidos en la auditoría histórica) para usar tres valores. Escrituras: Notas, Comidas, Peso, Báscula y Plan invalidan sus propias claves; «Sincronizar» invalida todo (`invalidateQueries()`), también `estado`.
- **P17-B/C, contrato y cliente** (T088–T089): nuevo `GET /api/v1/estado` (`EstadoResponse`: version, generated_at, actividades, sync, capabilities). Misma caché, misma marca ETag, mismo 304 y `fresco`, mismas defensas que `/dashboard`. Un único endpoint para la cabecera y el pie, no uno por componente. `/dashboard` se conserva sin cambios (compatibilidad; lo usa `/comparacion` por dentro). Fila nueva en el contrato `specs/0091-backend-api-local/contracts/api-v1.md` (lo exige el test de rutas), `docs/openapi-v1.json` regenerado con `comprobar.py contrato actualizar` y `schema.d.ts` con `npm run api:types`. Cliente: `Fuente.dashboard` pasa a `Fuente.estado`; `useDashboard` a `useEstado`.
- **P17-D, pruebas** (T090): contrato (`EstadoTest`: mismos datos que `/dashboard` sin su cuerpo, misma marca, 304, `fresco`, defensas; `CadaRutaTest` con 400/403/503), vitest (91 OK), fixtures `estado.json` (completo y mínimo, generados), `servidor.cjs`/`servidor_fixtures.py` y las especificaciones e2e actualizadas: ahora afirman una petición a `/estado`, una a `/vistas` y **ninguna** a `/dashboard`. **Los e2e de Playwright no se han podido ejecutar aquí**: el puerto 5290 da EACCES. Quedan para la verificación global.
- **P18** (T091–T094): `auditoria/duplicidad.py` compara subárboles idénticos de dos respuestas. Con los fixtures completos, `/dashboard` (15,6 kB) y `/vistas` (81,6 kB) comparten 1,4 kB (1,8 % de `/vistas`): el plan de semanas, la serie de FC y de tiempo de cada actividad y las frases del entrenador. Es duplicidad semántica real pero pequeña, y tras P17 la página ya no pide las dos respuestas, así que **no se elimina ningún campo** (no hay ganancia que justifique cambiar el contrato). A escala (500–5000 actividades) la proporción puede cambiar: se vuelve a medir en la verificación global antes de dar P18 por cerrado.

## T095 — Punto de control del bloque D (2026-12-12)

Commits: `/estado` 07039be, cliente b56a078, P18 (siguiente). Ejecutadas: contrato/OpenAPI/arquitectura (26), vitest (91), `tsc`, `eslint`, `api:check`, fixtures y topología. `format:check` de Prettier sale con avisos en 114 ficheros ya antes de este cambio (finales de línea del árbol): no se toca. SC-012 (bytes y peticiones por pestaña, e2e de las diez pestañas) queda para la verificación global; T087–T094 sin `[X]` y P17/P18 sin dar por hechos.

## T096 — Mapa del bloque E (2026-12-12)

- **P20-A, mapa de dependencias** (T097): `proyectar(D, X, PL, generado, hoy)` compone 14 vistas; todas dependen de `hoy` y de `generado`, y salvo las del plan (`semanas`, `carreras`, `planPestana`, `nutricion`, `comidaHoy`, `calendarioComidas`, `resumen`, `salud`) también de `D` (actividades) o de `PL`: `agenda`, `agendaDias` y `forma` usan actividades y salud; `actividad` y `hechas`, actividades y detalles; `nutricion`, el peso y las pasos; `resumen`, el análisis del entrenador (que sale de actividades, detalles y plan). Después, `instantanea.completar` añade cifras derivadas cruzando vistas, por lo que una vista no se puede recomponer sola sin repetir ese paso. Cambios que invalidan: una sincronización toca actividades, diario y métricas (casi todo); un apunte de peso o báscula solo `pl.weight`/`pl.bascula` (vistas `nutricion` y `peso`, y la coherencia); un cambio de plan, el plan y todo lo que cuelga de él; el día, `hoy` en todas.
- **Medición previa** (T098–T099, escenario sintético de 500 actividades con detalle, escala del bloque, `cProfile`, no del equipo del usuario): `componer` (datos del dashboard) ~360 ms y `proyectar` ~150–210 ms. Dentro de `proyectar`, el cálculo propio de las vistas es pequeño (`_actividad` ~45 ms y `_agenda_dias` ~44 ms bajo `cProfile`); lo grande era el normalizado final de números `_como_json_de_js` (~55 ms medidos sin `cProfile`, un 30 % de `proyectar`) más la copia por JSON de entrada y salida.
- **Decisión sobre P20-C**: **no se implementa recomposición selectiva**. Ahorraría, en el mejor caso (solo cambia el peso), una fracción de ~45–90 ms del cálculo de vistas, mientras que el resto de cada recomposición (leer la base, `componer` y el entrenador) se repite igual, y exigiría versionado por dependencias, el paso cruzado de `instantanea.completar` y concurrencia nueva en la caché: riesgo de datos obsoletos mayor que la ganancia. El plan del bloque lo prevé («si el beneficio no se confirma, proponer descarte y obtener decisión»): **propuesta de descarte de P20, pendiente de decisión del propietario**. P20 no está hecho ni descartado.
- **P19-C aplicado aquí** (T083–T084): `_como_json_de_js` hace un solo recorrido por tipo exacto con el camino general como respaldo. Equivalencia con la implementación anterior comprobada en `test_como_json_de_js` (casos límite, `NaN`/`inf`, subtipos, 300 estructuras aleatorias, 5000 elementos, y la misma repr), y por las pruebas de vistas, golden y contrato. Medido sobre la estructura real de 500 actividades: 55 → 38 ms por composición de vistas (~17 ms, un 32 % de esa función; ~10 % de `proyectar`). Es una mejora modesta, no «aceleración del cálculo completo». La copia por JSON de `proyectar` y `vistas_service.componer` no se toca (protege la caché de mutaciones). P19 sigue sin darse por hecho: falta el perfil residual a escala en la verificación global.

## T101 — Punto de control del bloque E (2026-12-12)

Pruebas ejecutadas: `test_como_json_de_js` (3), vistas y golden (`test_dashboard_service`, `test_proyeccion_vistas`, `test_pestanas`, contrato del dashboard; 32 en total, OK). SC-013 (comparación incremental frente a total) no aplica si el propietario descarta P20; si no, queda pendiente de decisión. T097–T100 sin `[X]`: T097 (mapa) y T098/T099 (decisión) están registrados arriba, T100 no se escribe por no haber implementación.

### Decisión del propietario sobre P20 (2026-12-12)

El propietario decide **mantener P20 abierto**: no se descarta. Sigue pendiente, sin implementación, y se reevalúa con el perfil residual a escala de la verificación global (SC-013). Si entonces la recomposición de vistas sigue pesando lo bastante, se diseña con el mapa de T097 y la reconstrucción total como referencia. Hasta entonces T098–T100 no se marcan.

## T102 — Mapa del bloque F (2026-12-12)

- **P21-A, fases** (T103), de la línea base `arranque.json` (p50, n=5): montaje 6,9 s en frío (compilar) y 0,25 s en reapertura; web lista ~1,0 s; API lista ~1,5 s; contenido visible 1,5–2,1 s después, de los cuales casi todo es la primera petición al dashboard (1,5–1,8 s: construir la lectura la primera vez); total 10,2 s en frío y 3,4 s en reapertura. `npm ci` queda fuera (se hace solo si falta o es antigua `node_modules`).
- **P21-B, qué se hace** (T104):
  1. `montaje.construir_dist` ya no copia de nuevo la web si `dist` ya es esa misma compilación (huella) para esa misma API, con `config.js` e `index.html` íntegros; la marca `.montado` se escribe lo último, así que una copia a medias se rehace entera. Medido aquí, sin Python arrancando: 88 → 56 ms por montaje (mediana de 5); el ahorro es pequeño.
  2. La API prepara la primera lectura (vistas y dashboard) en un hilo al arrancar, mientras el navegador se abre. Usa la misma caché y el mismo cerrojo: una petición que llegue durante la preparación espera ese resultado y no lo repite; un fallo no se guarda y solo se registra su tipo. No retrasa el arranque (el servidor escucha tras el inicio, sin esperar al hilo).
  3. `servidor_local` espera a que escuchen los puertos 5180 y 5182 antes de abrir el navegador (límite 60 s; si tarda más, lo abre igualmente), en vez de abrirlo nada más lanzar los procesos.
  No se toca la detección de cambios de código ni de versión (huella y marca de código), ni el contrato.
- **P21-C, fallos** (T105): una compilación fallida no deja `.huella` ni `.montado` (se escriben después de compilar y de copiar), así que no se sirve como buena; si un proceso propio se cierra al arrancar, no se abre el navegador, se cierra el otro y se devuelve 1; solo se miran los procesos lanzados aquí y los puertos de siempre: nada ajeno se cierra y un puerto ocupado sigue impidiendo arrancar.
- **P21-D, pruebas** (T106): `test_montaje` (10: misma web no se copia, otra API, otra compilación, falta algo, sin huella, marca al final), `test_lanzador` (navegador tras la espera, proceso que muere, `esperar_listo`), `test_arranque_en_caliente` (calentar, error sin datos, solo con la base real, sin construcciones dobles). El benchmark en entorno propio es `python -m backend.tests.performance.auditoria` (capa `arranque`, con `exigir_reproducible` y compilación aislada de P27/P28); no se ha ejecutado.

## T107 — Punto de control del bloque F (2026-12-12)

Ejecutadas: pruebas de montaje, lanzador y `.bat`, arranque en caliente, contrato, arquitectura y topología (44 y 21, OK). SC-014 (arranque medido con el harness, n suficiente) queda para la verificación global: el efecto de la preparación en caliente sobre «contenido visible» y de esperar a los puertos sobre el total **no está medido**, solo razonado. T103–T106 sin `[X]` y P21 sin dar por hecho.

## T108 — Mapa del bloque G (2026-12-12)

- **P22/P23, causa** (T109, T113): `EChart` creaba la gráfica (`echarts.init`), su observador y su DOM dentro de un efecto que dependía de `opciones`, y `opciones` cambia de identidad cada vez que `TimeSeriesChart`/`CategoryChart` reciben `series`, `x` o `barras` nuevos. Las páginas los construyen de nuevo en cada renderizado (p. ej. `Carreras` de Forma), así que cada repintado de la página destruía y creaba todas sus gráficas aunque los datos fueran iguales; lo mismo al cambiar de tema. Demostrado con una prueba que cuenta `init`: antes, 2 creaciones tras 5 repintados con datos iguales; ahora 1.
- **P22-B/P23-B, cambio** (T110, T114): (1) `EChart` crea **una** instancia por montaje y la repinta con `setOption(…, {notMerge: true})` cuando cambian datos o tema (no quedan restos; se libera al desmontar); (2) `useEstable` mantiene la referencia anterior mientras las series, el eje y las barras sean iguales (nombre, color, formato, valores), con lo que no hay repintado innecesario. Mismos valores, tooltips, tabla alternativa y accesibilidad; sin cambiar de renderer ni reducir puntos (P22-C no aplica: no se propone agregación visual). Sin `memo` indiscriminado.
- **P22-D/P23-D, pruebas** (T112, T116): `graficas.test.tsx` (5 pruebas: huecos, redimensionado, tema sin recrear, series iguales, datos distintos con `notMerge`, barras iguales); vitest completo 94 OK, `tsc` y `eslint` limpios. El perfil CPU×1/×4 y DOM/memoria en navegador no se ha ejecutado.
- **P24** (T117–T120): sin cambio. La lista ya muestra de 20 en 20, el orden de cada combinación viene calculado del backend y `listaFiltrada` (mapa por id, orden, búsqueda) cuesta 1,6 ms de mediana con 5000 actividades en Node (~6 ms con CPU×4): no hay coste demostrado que justifique índices ni memoización. La apertura de detalle y las peticiones rápidas dependen de P16/T079 (contrato bajo demanda), que sigue pendiente. P24 no está hecho.
- **P25** (T121–T124): sin cambio, **decisión de no necesidad**: la lista pinta como mucho `cuantas` filas (20 al empezar, +20 por pulsación), no las 5000; el DOM crece solo si el usuario pide más. No se añade librería de virtualización.
- **P26** (T125–T128): sin cambio, **decisión de no necesidad** con prueba: ECharts (589 kB, 198 kB gzip) ya se carga de forma diferida con la primera gráfica. Dividir las diez páginas con `lazy` (probado en una copia, no se ha dejado) baja el JS inicial de 494,5 a 414,2 kB (153,1 → 132,8 kB gzip), pero la primera página (Hoy) añade 22,7 kB (7,5 kB gzip), así que la ganancia neta al abrir es de ~13 kB gzip, a cambio de una petición más por pestaña, estados de carga y el fallo de chunk. En loopback no compensa.

## T129 — Punto de control del bloque G (2026-12-12)

Commit P22/P23: `perf(0096): las gráficas reutilizan su instancia…`. Ejecutadas: vitest (94), `tsc`, `eslint`, build. SC-015 (Forma, Actividad y carga inicial medidas en escritorio y móvil emulado) queda para la verificación global; T109–T128 sin `[X]` y P22–P26 sin dar por hechos (P24/P25/P26 con decisión de no necesidad registrada, pendiente de la verificación).

## T130 — Mapa del bloque H (2026-12-12)

- **P11, causa** (T131): en `sync_service.sincronizar`, `intentar("activities", …)` capturaba cualquier error de `get_activities_by_date`, lo anotaba y la función seguía hasta imprimir «Sync OK» y salir con código 0; el servicio y la API devolvían `{"estado":"ok"}`.
- **Semántica aprobada** (T131): éxito = todo bien; **incompleta** = falla la lista de actividades (lo demás se guarda, por ser independiente y con upsert); los fallos sueltos de diario, perfil o detalle siguen siendo avisos, como antes. Una lista vacía sigue sin tocar nada (ambigua, sin cambios).
- **Cambio** (T132, T133): `SincronizacionIncompleta`; `sincronizar` termina el resto, imprime «Sync INCOMPLETA …» (no «Sync OK») y la lanza; `garmin_sync.py` sale con un mensaje y código 1; `sync_launcher.motivo` da un mensaje fijo («Garmin no ha dado la lista de actividades; lo demás se ha guardado…») sin reenviar la salida de error. Reintentos, pausas y política de Garmin sin tocar; sin credenciales en mensajes.
- **Pruebas** (T134): integración con GarminFalso (lista fallida: salida distinta de 0, sin «Sync OK», diario guardado, sin actividades; reintento correcto y repetir sin duplicar), 3 unitarias del lanzador (mensaje fijo, error de la API, nueva sincronización posible) y la prueba de auditoría de «tiempo agotado» ajustada (ahora acaba con salida de error y sin reintento). Ejecutadas 48 pruebas: OK. Concurrencia ya cubierta por `UnaALaVezTest`. La comprobación HTTP sintética de `POST /sync` con un script fallido la cubre `test_la_api_responde_con_error_y_no_con_ok` a nivel de servicio; la HTTP real queda para la verificación global.

## T135 — Punto de control del bloque H (2026-12-12)

Commit `fix(0096): la sincronización no dice que fue bien…`. SC-016 (cero acceso real a Garmin, API/UI coherentes) queda para la verificación global; T131–T134 sin `[X]`, P11 sin dar por hecho. La UI muestra el mensaje de error de la API tal cual; no se ha revisado en navegador.

## T136 — Mapa del bloque I (2026-12-12)

- **P3-A (T137), inventario:** `comprobar.py` tenía 1543 líneas con la validación del plan dentro (`plan`, `_textos`, `_objetivo_y_bloques`, `_articulos`, constantes y ayudas, ~370 líneas) y el repositorio `training_plan` la importaba con un cambio de `sys.path`; los servicios `plan_service` y `dashboard_service` silenciaban su salida con `redirect_stdout` (global al proceso, no seguro con hilos). Hecho: ese inventario. **Pendiente:** módulos grandes restantes (`comprobar.py` sigue con ~1285 líneas de specs, git, auditoría, topología…), duplicidades y tipos débiles; no se ha hecho un inventario completo ni se ha reescrito nada más.
- **P3-B (T138), cambio:** `backend/app/domain/plan_validacion.py` (función pura `validar(plan, tipos, ts, tf, origen)` → errores, avisos, resumen; sin impresión ni ficheros) y `backend/app/repositories/plan_codigo.py` (lee `ui/plan.js`, que sigue siendo referencia de tipos de día y claves). `training_plan.es_valido` y `errores_del_plan` usan el dominio: ya no importa `comprobar` ni toca `sys.path`. `comprobar.py plan` conserva sus mensajes: salida idéntica a la anterior en 9 casos contrastados con la versión de `HEAD` (plan válido, carrera sin nombre, lunes erróneo, tipo desconocido, faltan secciones, hueco, sin sesiones, artículos vacíos, detalle inexistente).
- **P3-C (T139), cambio parcial:** quitados los dos `redirect_stdout` de los servicios (el validador ya no escribe); la CLI `plan.py` pasa `validar_con_detalle`, que sigue enseñando los errores (`  ERROR …`, sin la cabecera «Comprobando…»). `test_architecture.py` resuelve importaciones relativas y `from paquete import módulo`, prohíbe que el dominio dependa de api/servicios/repositorios/integraciones/cli y que el backend importe `comprobar`. **Pendiente:** partir `comprobar.py` por responsabilidades conservando CLI y códigos; el `redirect_stdout` que queda en `comprobar.py` (línea de `ci`) no es de flujos concurrentes.
- **P3-D (T140):** sin cambio: lint y tipado Python graduales exigen dependencias nuevas (p. ej. `ruff`, `mypy`) que no están aprobadas; se propone al propietario.
- **Pruebas:** `test_plan_validacion.py` (5), `test_architecture.py` (7), unitarias 192 OK, golden 2 OK, contrato 44 OK, repositorios y fixtures 38 OK. `comprobar.py reglas` OK. `comprobar.py docs` falla por descripciones que faltan en `docs/fuente/ficheros.json` para los ficheros nuevos de todos los bloques (también `estado.json` de las fixtures): se resuelve en el cierre de la spec con `docs/generar.py`.

## T141 — Punto de control del bloque I (2026-12-12)

Commit `refactor(0096): la validación del plan pasa a dominio puro…`. T137, T138, T139 y T140 sin `[X]`; P3 sin dar por hecho (queda P3-A completo, la partición de `comprobar.py` y el lint/tipado). SC-017 (golden/contratos/CLI/arquitectura/latencia/test concurrente de logging) para la verificación global.

## T142 — Mapa del bloque J (2026-12-12)

- **P4-A (T143), inventario sin herramienta de cobertura:** `coverage`, `hypothesis` y herramientas de mutación **no están instaladas ni aprobadas** (no están en `backend/requirements.lock`), así que no se ha medido cobertura por módulo ni rama. Recuento de pruebas por carpeta (funciones `test_`/`it`/`test`): backend unit 199, integration 39, contract 44, golden 2, performance 81; frontend unit 18, integration 34, e2e 25. Propuesta al propietario: aprobar `coverage` (medición), `hypothesis` (propiedades) y `mutmut` (mutación, solo módulos críticos con presupuesto de tiempo).
- **P4-B (T144), cambio parcial sin dependencias:** `test_guardas_regresion.py` aplica propiedades con semilla fija (300 planes corrompidos al azar: el validador informa, no se rompe; y es determinista y no modifica el plan). **Encontró un fallo real:** con `textos.sesiones` que no es un objeto, `validar` (y antes `comprobar.py plan`) lanzaba `TypeError` al contar sesiones; corregido (cuenta solo si es objeto). Faltan propiedades de cálculos y fechas del plan, límites y transacciones.
- **P4-C (T145) y P4-D (T146):** sin cambio. Los contratos runtime, concurrencia y sincronización falsa ya están cubiertos por bloques anteriores (A, B, H); migración/restauración y la mutación quedan sin hacer (la mutación necesita herramienta aprobada).
- **P7-A (T147), inspección:** `.github/workflows/ci.yml`: workflow «CI», job «calidad obligatoria» (check estable), `permissions: contents: read`, sin secretos, `persist-credentials: false`, acciones con `@vN`, dependencias de `ci/requirements.txt` y `npm ci`, concurrencia con cancelación. Reglas remotas (lectura, no modificadas): el ruleset activo «Protección de main» (id 28921741) solo tiene `deletion`, `non_fast_forward` y `pull_request` (0 aprobaciones); **no incluye ningún check requerido**; `branches/main/protection` responde 404 (no hay protección clásica). Es decir: «calidad obligatoria» existe pero no es obligatoria en GitHub.
- **P7-B (T148):** guardas deterministas añadidas: nombre y permisos del workflow, acciones fijadas, sin secretos; las mediciones no importan clientes de red y `servicios.pedir` rechaza cualquier host que no sea loopback. Bytes por escenario, conexiones/consultas y esquema de evidencia ya los comprueban las pruebas del bloque A–F; sin umbrales absolutos de tiempo.
- **P7-C (T149), diseño, no implementado:** un job aparte `workflow_dispatch` («rendimiento», no obligatorio) que instale las mismas dependencias fijadas, levante PostgreSQL efímero, ejecute `python -m backend.tests.performance.auditoria` con fixtures sintéticos y suba solo la evidencia agregada (JSON sin rutas ni cadenas, ya lo rechaza `medidas`) como artefacto; `permissions: contents: read`, caché de npm como el job actual, y comparación solo contra una ejecución del mismo entorno (procedencia). No se ha añadido el fichero: no se puede probar aquí un runner de GitHub.
- **P7-D (T150), propuesta (acción administrativa, no hecha):** añadir al ruleset una regla `required_status_checks` con el contexto «CI / calidad obligatoria» (comprobar el nombre exacto tras una ejecución real de la PR), `strict` desactivado al principio. Fallo: se corrige y se reejecuta; excepciones solo con permiso expreso del propietario y anotadas en la PR. No se ha cambiado ningún ruleset.

## T151 — Punto de control del bloque J (2026-12-12)

Commit de guardas, propiedades y corrección de `validar`. T143–T150 sin `[X]`; P4 y P7 sin dar por hechos. SC-018 queda para la verificación global.

## T152 — Mapa del bloque K (2026-12-12)

- **P5-A (T153), revisión sin cambio de superficie:** `validar_peticion` ya exige host loopback (`127.0.0.1`/`localhost`), `Origin` solo del frontend de 5180 y la cabecera `X-Notas: 1` (que no es autenticación: solo frena peticiones cruzadas desde páginas ajenas); CORS limitado a esos orígenes y métodos; `Cache-Control: no-store` y `nosniff`; errores 500 sin detalle (solo el tipo en el registro). No se abre acceso remoto. Hallazgo: no hay `Content-Security-Policy` ni `X-Frame-Options` en las respuestas de la API (la web de 5180 la sirve `frontend/serve.py`): no se ha añadido por no cambiar el contrato; se propone.
- **P5-B (T154):** `npm audit --omit=dev --audit-level=high`: 0 vulnerabilidades. Python: 28 paquetes fijados con huellas en `backend/requirements.lock`; no hay `pip-audit` instalado ni aprobado, así que no se ha auditado el lock (propuesta). Workflow de CI revisado en J: permisos de solo lectura y sin secretos.
- **P5-C (T155), hallazgo importante, sin cambio:** `schema.sql` activa `ROW LEVEL SECURITY` en las tablas pero **no define ninguna política ni `FORCE ROW LEVEL SECURITY`**: el rol propietario que usa la aplicación se salta la RLS, así que el aislamiento entre usuarios depende solo del filtrado `user_id` de los repositorios. Cambiar roles, políticas o migraciones necesita tu aprobación (y copia de seguridad previa; bloque L). Sí he añadido la prueba: con un conjunto de una sola conexión reutilizada, el usuario y el «otro» alternan 3 veces y cada uno ve y escribe solo lo suyo (escritura parametrizada, nada a medias); `test_repositories` 19 OK.
- **P5-D (T156), cambio:** el middleware leía el cuerpo entero (`await request.body()`) antes de mirar su tamaño: un cuerpo grande se acumulaba en memoria. Ahora `cuerpo_aceptable` decide por `Content-Length` (≤ 20000 y numérico) antes de leer, y un cuerpo troceado sin longitud se rechaza con el mismo 400; el contrato (código y mensaje) no cambia. Los esquemas de entrada ya son estrictos (`extra="forbid"`, tipos estrictos) y los errores no llevan datos. Prueba: `test_limite_cuerpo.py` (2) y los 40 de contrato/pestañas OK. Lo que sigue pendiente: límites de longitud en los modelos de Pydantic (hoy los comprueban los servicios).

## T157 — Punto de control del bloque K (2026-12-12)

Commit `fix(0096): el límite del cuerpo…`. T153–T156 sin `[X]`; P5 sin dar por hecho. SC-019 queda para la verificación global.

## T158 — Mapa del bloque L (2026-12-12)

- **P6-A (T159), inventario:** `backend/db/schema.sql` (idempotente, RLS activada sin políticas: ver bloque K) y cuatro ficheros en `migrations/` (`0057_usuarios`, `0057_deshacer` —destructiva, fuera de toda actualización—, `0060_bascula`, `0064_comidas`). No había ninguna orden de copia ni registro de versión de esquema. RPO/RTO y dónde guardar las copias son **decisión tuya**: no se han fijado; propuesta razonable para uso personal: copia antes de cada migración y semanal, RPO de una semana, RTO de una hora.
- **P6-B (T160), implementado:** `backend/app/cli/copia.py` (`crear`, `verificar`, `restaurar`) con `pg_dump -Fc -n garmin`/`pg_restore`: solo loopback, contraseña por el entorno del proceso (no por argumentos ni pantalla), se niega a guardar dentro del proyecto, verifica el índice de la copia y que trae las tablas, borra una copia que no verifica, y restaura solo en otra base vacía (nunca sobre la activa ni sobre datos). Sin retención automática ni cifrado: la retención y la custodia del fichero son tuyas. Prueba `test_copia.py` (6) en clúster efímero con datos inventados: crear, verificar, restaurar en otra base (1 pesaje, 2 usuarios), rechazo sobre la activa o sobre una base no vacía, carpeta del proyecto, copia truncada/vacía/inexistente, sin contraseña en la salida, host no loopback. 6 OK. No se ha hecho ninguna copia ni restauración de la base real.
- **P6-C (T161), solo diseño:** documentado en `backend/db/README.md`: cada migración en transacción y tras una copia verificada; propuesta (sin aplicar) de tabla `garmin.migraciones` y de una comprobación previa que se niegue a arrancar con un esquema más nuevo que el código. No se ha tocado el esquema.
- **P6-D (T162), runbook:** sección en `backend/db/README.md` (caída de API o base, restauración en base nueva, nueva sincronización —el fallo de la lista de actividades se ve como error, P11— y comprobaciones posteriores). Tiempos de restauración medidos: 18 s para las 6 pruebas con una base casi vacía; no representativo.

## T163 — Punto de control del bloque L (2026-12-12)

Commit `feat(0096): orden de copia, verificación y restauración…`. T159–T162 sin `[X]`; P6 sin dar por hecho (faltan registro de migraciones, preflight y ensayo con datos de tamaño real). SC-020 queda para la verificación global. `comprobar.py reglas` OK.

## T164 — Mapa del bloque M (2026-12-12)

- **P8-A (T165), inventario:** ya existen, de la spec 0094, capturas de Hoy en 9 tamaños y 2 temas (`specs/0094-diseno-premium/capturas`), referencias aprobadas (`referencias/`), `frontend/tests/visual/` (capturas, árbol de accesibilidad, revisión) y los e2e `accesibilidad.spec.ts` (axe WCAG 2.2 A/AA en las diez pestañas, claro y oscuro), `accesibilidad-manual.spec.ts`, `layout.spec.ts`, `tema.spec.ts` y `charts.spec.ts`. Los e2e **no se podían ejecutar** en este equipo: el puerto 5290 daba `EACCES` (no está en los rangos excluidos de Windows; causa no determinada). Se ha hecho configurable (`GARMIN_E2E_PUERTO`, mismo nombre que ya leía `servidor.cjs`) y con el puerto 5391 **pasan 8/8** (axe claro y oscuro; gráficas de todas las pestañas y de la ficha en escritorio, tableta y móvil, ambos temas) sobre el código con los cambios del bloque G.
- **P8-B/C/D (T166–T168):** sin cambio. No hay problemas visuales observados que justifiquen un rediseño (no se impone uno no aprobado); los snapshots de píxeles con tolerancia, la revisión con lector de pantalla real y la integración en el job de CI siguen sin hacer (dependen del job de P7-C, no creado, y de revisión humana tuya).

## T169 — Punto de control del bloque M (2026-12-12)

Único cambio: puerto de Playwright. T165–T168 sin `[X]`; P8 sin dar por hecho. SC-021 queda para la verificación global (el resto de e2e se ejecutará en T186).

## T170 — Mapa del bloque N y consolidación A–M (2026-12-12)

Candidato de la rama `chore/0096-auditoria-rendimiento` frente a `origin/main`: 69 commits, 259 ficheros, +87 523 / −381 (casi todo fixtures regenerados y specs). Nada se ha publicado.

### Estado por pendiente (qué hay hecho y qué no; ningún Pn se da por hecho hasta T191)

| Pn | Bloque | Hecho en código | Sin hacer / decisión |
|---|---|---|---|
| P10, P27, P28 | A | Navegador sin `comprobar`, procedencia reproducible, compilación en frío aislada | Verificación con tandas repetidas (global) |
| P12, P13, P14 | B | Conjunto de conexiones, huella de código con escaneo acotado | P14: sin cambio (una conexión por solicitud demostrada); conteos reales, global |
| P15, P16 | C | Proyección jsonb del detalle usado; `leer_detalle_actividad` | Endpoint y cliente del detalle (T079), medición a 100–20 000 filas |
| P17, P18 | D | `GET /estado`, la página ya no pide `/dashboard` | Ningún campo retirado (solape 1,8 %) |
| P19 | E | `_como_json_de_js` en una pasada | Copia JSON de `proyectar`/`componer` se mantiene a propósito |
| P20 | E | — | **Abierto por decisión del propietario**; reevaluar con el perfil a escala |
| P21 | F | Montaje con marca, calentamiento, espera de puertos | Sin medir (SC-014) |
| P22, P23 | G | Instancia ECharts reutilizada, `useEstable` | Perfil CPU×1/×4 en navegador |
| P24, P25, P26 | G | — | No necesario, con medidas |
| P11 | H | Fallo de la lista = error observable | HTTP real de `POST /sync` |
| P3 | I | Validación del plan a dominio puro; arquitectura reforzada | Inventario completo, partir `comprobar.py`, lint/tipado (dependencias) |
| P4, P7 | J | Guardas de CI/sin red, propiedades con semilla (halló un fallo) | Cobertura, hypothesis, mutación; job de rendimiento; check requerido en GitHub (administrativo) |
| P5 | K | Límite de cuerpo por longitud, aislamiento con conexiones reutilizadas | **RLS sin políticas** (decisión del propietario); CSP; `pip-audit` |
| P6 | L | `copia.py` y runbook | Registro de migraciones, RPO/RTO |
| P8 | M | e2e axe y gráficas ejecutados (8/8) | Snapshots de píxeles, lector de pantalla |

### P1 (T171–T174)

- **Endpoints** (22): salud, `/dashboard`, `/estado`, `/vistas`, `/comparacion`, plan (4), notas (4), comidas (4), peso (3), báscula (3) y `POST /sync`. Datos: `leer_todo` (con proyección del detalle), plan y caché con ETag/304, invalidada por huella de datos y de código acotada.
- **Invariantes** y su responsable: resultados deportivos y plan → pruebas golden (spec 0095, intactas); usuarios y transacciones → `test_repositories` (con el conjunto de conexiones, bloque K); errores y contrato → `test_openapi`/`test_dashboard`; ETag → `test_cache`. Ningún bloque de este informe cambió una fórmula deportiva ni el plan.
- **Camino redundante:** `GET /dashboard` ya no lo usa la página (usa `/estado` y `/vistas`); sigue teniendo consumidores en pruebas, en el harness de medición y en el contrato aprobado. **No se retira** sin tu aprobación: documentado como candidato.
- **Matriz final comparativa (T174):** preparada en `backend/tests/performance/auditoria` (API, SQL, CPU/RSS, bytes, escala, caché); su ejecución con los datos finales es T187.

### P2 (T175–T178)

- Diez pestañas × tres tamaños × dos temas: cubiertas por `charts.spec.ts`/`accesibilidad.spec.ts` (ejecutados parcialmente, M); modo conectado (único modo desde la spec 0095). Rutas y comportamiento sin cambios; la carga por pestaña usa `/estado` + `/vistas`. Perfiles CPU×1/×4: pendientes de medir (T187).

### P9 (T179–T182)

- **Duplicación revisada, sin retirar nada:** `ARQUITECTURA.md`, `CHANGELOG.md`, `docs/criterios.md`, `docs/fuente/*` y `specs/` son la fuente única de cada tema; los `*.borrador.md` de `planificacion-futura/` son material de diseño aprobado (no se tocan). La documentación generada se rehace con `docs/generar.py` (T189); hoy `comprobar.py docs` falla por descripciones nuevas pendientes en `docs/fuente/ficheros.json`. No se reescribe historia Git.
- **Operación diaria, instalación, backup y recuperación:** `backend/db/README.md` (copia, ensayo de restauración, recuperación) y `CLAUDE.md`; la actualización de `ARQUITECTURA.md`/README es T189.
- **Auditoría final (T182):** se hará en T191 comparando con `origin/main` (0095) y con las mediciones de T187; lo medido se separa de lo cualitativo.

### Decisiones tuyas pendientes (resumen)

1. P20: mantener abierto o descartar tras el perfil a escala. 2. RLS: políticas y `FORCE` (con copia previa). 3. Dependencias: `coverage`, `hypothesis`, `mutmut`, `ruff`/`mypy`, `pip-audit`. 4. Check requerido «CI / calidad obligatoria» en el ruleset de main. 5. RPO/RTO y registro de migraciones. 6. Retirar o no `GET /dashboard`. 7. CSP/`X-Frame-Options`. 8. Revisión humana con lector de pantalla.

## T183 — Punto de control del bloque N (2026-12-12)

Solo documentación. T171–T182 sin `[X]` (se cierran con T191); SC-022 queda para la verificación global.

## Verificación global — resultados parciales (2026-12-12)

Candidato: rama `chore/0096-auditoria-rendimiento` en `612274b`. Todo con datos inventados, sin Garmin ni base real. **La verificación global NO está completa**; esto es lo ejecutado hasta ahora.

| Batería | Orden | Resultado |
|---|---|---|
| Backend completo (unitarias, integración con PostgreSQL efímero, contratos, golden, rendimiento) | `python -m unittest discover -s backend/tests -t .` con `PYTHONPATH=backend` | **374 pruebas, OK** (325 s). Salida en `verificacion-global/backend-bateria.txt` |
| Frontend: contrato de API, tipos, lint, build | `npm run api:check`, `typecheck`, `lint`, `build` | OK (build avisa de chunks > 500 kB: ECharts, ya diferido) |
| Frontend: Vitest | `npm run test` | **94 pruebas, OK** |
| Frontend: Playwright + axe | `GARMIN_E2E_PUERTO=5391 PLAYWRIGHT_CHANNEL=msedge npx playwright test` | **43 de 43 OK** (diez pestañas, claro y oscuro, 320/375/768/1280 px, axe, gráficas, datos parciales) |
| `comprobar.py reglas` | | OK |
| `comprobar.py docs` | | **FALLA**: faltan descripciones en `docs/fuente/ficheros.json` de los ficheros nuevos (T189) |
| `format:check` (Prettier) | | Falla en 114 ficheros por saltos de línea de Windows (ya antes de 0096); con `--end-of-line auto` solo `tsconfig.app.json` y `test-results/.last-run.json`, no tocados |

Total ejecutado: **511 pruebas automáticas en OK**, más las comprobaciones estáticas.

**Defectos propios encontrados y corregidos (T188):** formato de cuatro ficheros nuevos; el origen del servidor de fixtures estaba escrito a mano (5290) en `tests/e2e/comun.ts` y 14 e2e fallaban al cambiar el puerto (el 5290 daba `EACCES` en este equipo): ahora sigue a `GARMIN_E2E_PUERTO`.

**Medición comparativa final (T187): incompleta.** Se lanzó el perfil `completo` y se paró antes de terminar. Capas guardadas en `verificacion-global/` (`arranque`, `backend`, `sql`, `perfiles`, `escala`) y el avance en `medicion-parcial.txt`. Lo visto: API a 500 actividades con p50 ≈ 110–160 ms en rutas calientes y 0,9–1,6 s en recalculados (n = 5 a 50), sin comparar aún con la línea base. **`arranque.json` no sirve:** 0 muestras exitosas (frío: `CalledProcessError` ×5; reapertura: `RuntimeError` ×5). En una repetición posterior el arranque se negó porque los puertos 5180/5182 estaban ocupados por procesos huérfanos de la propia medición (`auditoria.hijo`), que se cerraron; no se llegó a repetir la capa, así que la causa del `CalledProcessError` del arranque en frío **no está diagnosticada**. Las capas web y sync no terminaron.

**Pendiente de la verificación global:** repetir arranque (T187) y terminar web, escala y sync; comparar con la línea base; documentación (T189); `comprobar.py ci` (T190); conciliación (T191) y handoff (T040).

## T192 y T193 — guarda de memoria de la escala y caso de 20 000 actividades (P29, 2026-12-12)

Datos sintéticos, base desechable y puertos propios; nunca la base real ni Garmin. Evidencias en `verificacion-global/escala-2500-memoria.json`, `escala-5000-memoria.json` y `escala-20000.json`.

**Corrección de lo dicho antes:** el «unos 30 KB por actividad» salía de `tracemalloc` (solo la composición en Python). El consumo real del servidor, medido como pico de RSS, es mucho mayor.

| Actividades | Pico RSS del servidor | Por actividad |
|---|---|---|
| 2500 | 700 MB | 280 KB |
| 5000 | 1298 MB | 260 KB |
| 20 000 | 4693 MB | 235 KB |

Ajuste lineal con 2500 y 5000: 239 KB por actividad sobre una base de 103 MB, que predecía 4,9 GB para 20 000 y se midió 4,7 GB. Se fija `MEMORIA_POR_ACTIVIDAD = 300 000` (≈7 % sobre lo máximo observado en 2500/5000); la guarda del 80 % de la memoria libre se conserva. Prueba: `backend/tests/unit/test_guarda_memoria_escala.py` (5 OK).

**Caso de 20 000 actividades (primera medición, p50; `--perfil completo`, n pequeña, sin comparar con la línea base):**

| Escenario | Resultado |
|---|---|
| `/dashboard` frío (n=1) | 28,1 s |
| `/dashboard?fresco=true` (n=2) | 18,4 s |
| `/dashboard` caliente (n=10) | 715 ms |
| `/dashboard` 304 (n=10) | 17,7 ms |
| `/vistas` primera (n=1) | 14,8 s |
| `/vistas` caliente (n=10) | 648 ms |
| Cuerpo de `/dashboard` y `/vistas` | 113 MB |
| Web Hoy, escritorio claro, CPU×1 | carga visible 1,88 s; 113,9 MB transferidos; 44 207 nodos DOM |

Conclusión: con 20 000 actividades el recálculo en frío tarda 15–28 s, el servidor usa hasta 4,7 GB y cada respuesta pesa 113 MB. Es lo que justifican P31 y P33; hoy no se optimiza nada de esto, solo se mide. Para tu volumen real conviene saber cuántas actividades hay.

## T194 y T195 — línea base con 5000 actividades y lectura incremental (P35, 2026-12-12)

Datos sintéticos y base desechable. Línea base completa en `verificacion-global/perfiles-5000-base.json` (`--capa perfiles --tamano 5000`, 1 repetición, con `tracemalloc`: los tiempos incluyen su sobrecoste).

| Fase con 5000 actividades (antes) | Tiempo |
|---|---|
| `leer_todo` | 3118 ms (78 % es decodificar JSON; pico 664 MB) |
| `componer_datos` | 996 ms |
| `componer_vistas` | 3107 ms |
| serializar dashboard / vistas | 181 / 161 ms |

**T195.** `leer_todo` guarda lo ya decodificado por base y usuario y solo pide las filas nuevas o con `actualizado` distinto (actividades y diario). Medido sin `tracemalloc`, 5000 actividades:

| Lectura | Antes | Después |
|---|---|---|
| Primera (todo) | 2420–3100 ms | 2431–2591 ms |
| Sin cambios | 2420–3100 ms | **226 ms** |

Salida idéntica a la lectura completa (comparada en JSON ordenado). Pruebas: `backend/tests/integration/test_lectura_incremental.py` (4 OK: equivalencia tras actualizar, insertar, borrar y cambiar el diario; mismo objeto sin cambios; los cálculos no modifican lo guardado; aislamiento entre usuarios) y la prueba unitaria de `leer_todo` adaptada. Integración 50 OK, contrato 44 OK, golden 2 OK, unitarias 207 OK.

**Límite conocido:** si alguien cambia una fila con SQL directo sin poner `actualizado = now()`, la lectura guardada no se entera hasta reiniciar el servidor. Todas las escrituras de la aplicación lo ponen. `olvidar_actividades()` lo vacía.

## Efecto acumulado con 5000 actividades (P35 y primera parte de P31, 2026-12-12)

Misma capa `escala` (`--escala-tamano 5000 --repeticiones 2`, datos sintéticos), antes en `escala-5000-memoria.json` y después en `escala-5000-tras-P35.json`. n pequeña (1–2 muestras en lo lento): orden de magnitud, no intervalo de confianza.

| Petición (p50) | Antes | Después |
|---|---|---|
| `/dashboard` frío | 6419 ms | 5033 ms |
| `/dashboard?fresco=true` | 4561 ms | **1301 ms** |
| `/vistas` primera | 3497 ms | **1955 ms** |
| `/dashboard` caliente | 198 ms | 183 ms |
| `/vistas` caliente | 176 ms | 153 ms |
| Pico RSS del servidor | 1298 MB | 1300 MB |

Lo que cambia: una recarga con los datos ya leídos (nota, peso, plan) deja de decodificar todo el histórico. El arranque en frío sigue pagando la primera lectura completa. La memoria no baja: P35 guarda lo decodificado, que antes ya estaba vivo en la respuesta cacheada. T196 (convertir una sola vez), T197, T198 y T199 siguen abiertas; hasta T200 no hay medición con 20 000 después de los cambios.

## T198 — `/vistas` sin la ficha de cada actividad (P33, 2026-12-12)

Contrato nuevo: `GET /api/v1/vistas/actividad/{id}` (la ficha, misma marca ETag, 404 si no existe); `/vistas` ya no lleva `actividad.detalle`. Documentado en `specs/0091-…/contracts/api-v1.md`; `docs/openapi-v1.json` y `frontend/src/api/generated/schema.d.ts` regenerados; fixtures regenerados con `fichas.json`. La web pide la ficha al abrir la actividad (`useDetalleActividad`).

Datos sintéticos, 5000 actividades (`escala-5000-tras-P35.json` frente a `escala-5000-tras-P33.json`):

| Medida | Antes | Después |
|---|---|---|
| Cuerpo de `/vistas` | 29,2 MB | **4,9 MB** (−83 %) |
| Web Hoy: transferido | 30,4 MB | **6,1 MB** |
| `/vistas` caliente (p50) | 153 ms | 31 ms |
| Web Hoy: carga visible (p50, n=2, la primera muestra incluye el arranque) | 641 ms | 351 ms |

Con 20 000 actividades el cuerpo pasaría de 113 MB a unos 19 MB si escala en línea recta (estimación, se medirá en T200).

Pruebas: contrato 44 OK (rutas, formas y OpenAPI incluyen la ruta nueva), integración 50 OK, unitarias 207 OK, golden 2 OK; frontend `api:check`, `tsc -b`, eslint, prettier y build OK; Vitest 94 OK; Playwright 43 OK.

Límites: el servidor sigue calculando la ficha de todas las actividades al recalcular las vistas (solo se deja de enviarlas). Computarlas bajo demanda queda como mejora posible. Con un id inexistente la ruta da 404 con la forma `ApiError`.

## T199 — el arranque con 0 muestras: causa y medición (P34, 2026-12-12)

**Causas (eran dos, no una):**

1. **Arranque en frío (`CalledProcessError`):** `src/test/render.tsx` importa `tests/fixtures/*.json` y `tsc -b` (parte de `npm run build`) los comprueba. La copia aislada de la compilación (P28) solo llevaba `src` y los ficheros de configuración, así que `npm run build` fallaba en la copia con TS2307. Corrección: `tests/fixtures` pasa a ser entrada de la compilación (`frontend/montaje.py`, `ENTRADAS`, sin `__pycache__`) y la copia la incluye. Efecto colateral correcto: el marcador `.huella` cambia una vez y se recompila.
2. **Reapertura (`RuntimeError`):** `visible.cjs` esperaba la respuesta de `GET /api/v1/dashboard`, que la página dejó de pedir con P17 (usa `/estado` y `/vistas`); esperaba hasta agotar el tiempo. Ahora espera a `/vistas` y la medida se llama `peticion_vistas`.

Prueba nueva: la copia incluye `tests/fixtures` y no `__pycache__` (`test_compilacion.py`). Evidencia: `verificacion-global/arranque-corregido.json` (`--capa arranque --repeticiones 3`, 500 actividades sintéticas, 3 muestras válidas cada una, 0 fallos).

| Arranque (p50, n=3) | Línea base de la spec (T011) | Ahora |
|---|---|---|
| Frío (compilando y abriendo) | 10,2 s | 7,5 s (montaje 5,2 s, API lista 1,9 s, contenido visible 0,32 s) |
| Reapertura | 3,4 s | **1,46 s** (montaje 0,22 s, web y API 0,9 s, contenido visible 0,30 s) |

Precaución: la línea base esperaba `/dashboard` y ahora se espera `/vistas`, así que la comparación es del mismo flujo de usuario (hasta ver contenido) pero no de la misma petición. n=3: orden de magnitud.

## T200 — caso de 20 000 actividades tras el bloque P (2026-12-12)

Datos sintéticos, `--perfil completo --capa escala --escala-tamano 20000`. Antes: `escala-20000.json`; después: `escala-20000-tras-bloque-P.json`. n pequeña en lo lento (1–2 muestras): orden de magnitud, no intervalo de confianza. Mismo equipo y misma semilla.

| Medida (p50) | Antes | Después |
|---|---|---|
| `/dashboard?fresco=true` (recarga tras un cambio) | 18,4 s | **4,9 s** |
| `/vistas` primera | 14,8 s | 11,3 s |
| `/vistas` caliente | 648 ms | **92 ms** |
| Cuerpo de `/vistas` | 113 MB | **15,9 MB** |
| `/dashboard` en frío | 28,1 s | 22,5 s |
| `/dashboard` caliente / 304 | 715 ms / 18 ms | 700 ms / 18 ms |
| Web Hoy: carga visible | 1,88 s | **0,91 s** |
| Web Hoy: transferido | 114 MB | **16,5 MB** |
| Pico RSS del servidor | 4,7 GB | 5,3 GB (**sube**) |

**Alcanzado:** recargas tras un cambio 3,8 veces más rápidas, respuesta de las vistas 7 veces más pequeña y la página 2 veces más rápida de ver.

**No alcanzado:** el arranque en frío sigue en unos 22 s (la primera lectura completa y el primer cálculo no cambian) y la memoria no baja: sube 0,6 GB porque ahora se conserva lo ya decodificado y las fichas aparte. `/dashboard` sigue pesando 113 MB, aunque la página ya no lo pide. T196 queda a medias (una copia JSON menos) y T197 sin hacer. Para 534 actividades nada de esto se nota; el objetivo es no quedarse sin margen hasta 20 000.

## T201 — leer de la base solo lo que se usa (P36, 2026-12-12)

**Por qué:** los fixtures de la medición son mucho más pequeños que los datos reales. En la base local (solo agregados, ningún valor): 534 actividades con 9,3 KB de texto de resumen, 58,8 KB de detalle y 48,6 KB de series de media (292 muestras de unas 22 columnas). El cálculo lee 22 claves del resumen y 6 columnas de cada muestra. Por eso la medición con 20 000 actividades de la spec no reflejaba la lectura real: era optimista.

**Qué:** `PROYECCION_DATOS` y la proyección de `series` en `PROYECCION_DETALLE` (`backend/app/repositories/garmin_data.py`) traen solo esas claves y esas columnas; los descriptores se reindexan. Referencia en Python (`proyectar_datos`, `proyectar_detalle`) y pruebas: unitarias (claves, equivalencia de filas) e integración con PostgreSQL desechable sobre 16 formas de serie (completa, sin potencia ni cadencia, descriptor repetido, sin muestras, índices no enteros, no objeto…), comparando SQL, referencia y ficha del cálculo completo. Unitarias 211 OK, integración 52 OK, contrato 44 OK, golden 2 OK.

**Medido** (`verificacion-global/lectura-series-5000.txt`; series sintéticas del tamaño real: 300 muestras de 22 columnas; solo la consulta de detalle, con `tracemalloc`):

| Actividades | Lectura antes | Lectura ahora | Memoria Python antes | Ahora | Ficha por actividad |
|---|---|---|---|---|---|
| 2000 | 10,1 s | 5,6 s | 607 MB | 293 MB | 72 → 24 KB |
| 5000 | 24,9 s | 13,9 s | 1518 MB | 731 MB | 74 → 26 KB |

**Límite:** con series reales la lectura en frío con 20 000 seguiría en torno a 56 s (extrapolado, no medido). Lo que queda es el coste de procesar el JSON en PostgreSQL y decodificarlo. La salida de la web es la misma. La solución estructural (guardar la serie compacta al sincronizar, P37) cambia el esquema y queda pendiente de tu decisión. Las lecturas siguientes no lo pagan (lectura incremental, P35).

## T202 — detalle compacto guardado al sincronizar (P37, aprobado 2026-12-12)

**Corrección de T201.** Las cifras de T201 (24,9 → 13,9 s) se midieron con `tracemalloc` activo, que multiplica el coste de decodificar JSON y distorsionaba la comparación. Sin él, con series sintéticas del tamaño real (300 muestras de 22 columnas) y 5000 actividades (`verificacion-global/lectura-series-5000-p37-sin-tracemalloc.txt`):

| Lectura del detalle | Tiempo | Ficha por actividad |
|---|---|---|
| Antes de P36 (claves, series completas) | 5,6 s | 74 KB |
| T201: recortar las series al leer | 10,6 s | 26 KB |
| T202: columna `detalle_compacto` guardada | 2,8 s | 26 KB |

Recortar al leer era **más lento** que no recortar (PostgreSQL gasta más procesando el JSON que lo que se ahorra); la memoria sí bajaba (731 frente a 1518 MB con `tracemalloc`). Por eso T202 guarda el resultado al escribir y T201 deja de recortar al leer: la lectura es la mitad de lenta que antes de P36 en el peor caso y la mitad de ficha en memoria.

**Qué:** `ALTER TABLE … ADD COLUMN IF NOT EXISTS detalle_compacto`, función `garmin.compactar_detalle(d)`, disparador `BEFORE INSERT OR UPDATE OF detalle` y relleno de lo anterior, todo en `backend/db/schema.sql` (idempotente; el relleno no toca `actualizado`, así que la lectura incremental no se invalida). Se aplica con `psql -f backend/db/schema.sql` tras una copia verificada (`backend/db/README.md`); mientras no se aplique, el código lee como antes. Pruebas: unitarias (el esquema lleva la misma expresión que el código), integración con PostgreSQL desechable (relleno al insertar y al cambiar el detalle, sin detalle, reaplicar el esquema dos veces sin tocar `actualizado`, fila sin rellenar y base sin la columna dan la misma ficha, 16 formas de serie).

**Límite:** con 20 000 actividades reales la lectura en frío sería de unos 11 s extrapolados (no medido) y solo hasta que se cachea. No se ha aplicado el esquema a tu base: lo hace `psql` cuando quieras, tras la copia.

**Aplicado a la base local (2026-12-12, con tu aprobación).** Copia creada y verificada fuera del proyecto (12,6 MB, `copia.py crear` y `verificar`), esquema aplicado con `psql -1 -f backend/db/schema.sql` (una sola transacción, sin errores), 534 actividades rellenadas (534 con detalle y 534 con detalle compacto). Tamaño medio del detalle: de 58,8 KB a 25,8 KB. La copia no va a git.

## T196 y T197 — recálculo de las vistas (P31 y P32, 2026-12-12)

**T196:** se intentó quitar también la copia JSON de entrada de `vistas_service.componer` (760 → 559 ms con 5000 actividades) y **se revirtió**: esa copia normaliza las claves de `details` (en memoria pueden ser enteros) y sin ella las fichas de Actividad salían vacías. Lo detectó la batería global (`frontend.tests.test_fixtures`, `fichas.json` distinto del generador), no mi prueba inicial, que usaba entradas con claves de texto. Queda `test_componer_sin_copia`, que compara fichas con claves enteras y de texto. Resultado neto de P31: una copia JSON menos (la segunda, T196 anterior), no dos.

**T197:** perfil de `_actividad` con 5000 actividades, plano (ninguna función por encima del 6 % del recálculo); no se toca. Es un resultado de medición, no una optimización.

**Defecto hallado por la batería global (corregido):** el servidor de fixtures de la medición web (`frontend/tests/lib/servidor_fixtures.py`) no servía `/vistas/actividad/ID` desde P33, y `test_web` fallaba («actividad.detalle no termina a tiempo»). Ahora sirve las fichas guardadas; `test_web` OK.

## Marcado de los bloques A–N (2026-12-12)

Tras la batería global (backend: **402 pruebas OK**, `verificacion-global/backend-bateria-2.txt`; frontend: `api:check`, `tsc`, `eslint`, Vitest 94 y Playwright 43 OK; la primera pasada halló dos fallos propios, corregidos: servidor de fixtures de la medición web y la copia de entrada de `componer`) se marcan **97 tareas** de A–N cuyo entregable existe y está probado, o cuya decisión de «no necesario» consta con su medida (P14, P18, P24, P25, P26). Los ficheros de pruebas de cada bloque existen y han pasado.

**Quedan sin marcar, con su motivo:**

| Tareas | Motivo |
|---|---|
| T070 | Comparación de huella y caché con el harness final: va con T187 |
| T098–T100 | P20 abierto por decisión tuya (A1) |
| T120, T123, T124, T127, T128 | P24–P26: sin código ni pruebas propias porque se decidió que no hacían falta |
| T137, T139, T140 | P3: inventario completo, partir `comprobar.py` y lint/tipado (dependencias, A3) |
| T143–T146 | P4: `coverage`, `hypothesis`, `mutmut` sin aprobar (A3) |
| T149, T150 | P7: job de rendimiento sin crear y check requerido en GitHub (A4) |
| T154–T156 | P5: `pip-audit` (A3), RLS sin políticas (A2) y límites en Pydantic |
| T161 | P6: registro de migraciones y RPO/RTO (A5) |
| T166–T168 | P8: snapshots y lector de pantalla (A8) |
| T173, T180–T182 | Retirar `/dashboard` (A6), simplificar documentación, operación diaria y auditoría final: T189 y T191 |
| T184–T191, T040–T042 | Cierre global y entrega |

## T189 y T190 — documentación y comprobación final (2026-12-12)

`ARQUITECTURA.md`, `CHANGELOG.md`, `docs/criterios.md` (filas SC-008 a SC-023, con veredictos honestos: ninguna «Cumple» entera salvo lo medido), `docs/fuente/ficheros.json` (30 ficheros nuevos) y `historial.json`; `docs/ingenieria-inversa.html` regenerado con `docs/generar.py`. `comprobar.py ci` en una copia limpia de la rama (`git clone --local`): **19 de 19 obligatorias en OK** (`verificacion-global/comprobar-ci.txt`); `docs` y `specs` OK. En la carpeta principal `comprobar.py docs` sigue fallando solo por los ficheros sin seguimiento `android/`, `apk/` y `connectiq/`, que no son de esta spec y no se han tocado: en una copia limpia no existen.

## T184, T187, T070, T188, T191 — candidato, medición final y conciliación (2026-12-12)

**Candidato (T184):** rama `chore/0096-auditoria-rendimiento` en `c65d0e1`, antes de esta sección. Sin Garmin ni base real, salvo el esquema aplicado con tu permiso.

**Medición final (T187, T070):** `verificacion-global/arranque-final.json`, `backend-final.json` y `comparacion-final.md`, misma metodología que la línea base (datos inventados, 500 actividades, n=5, perfil base).

| Medida | Línea base | Ahora |
|---|---|---|
| Arranque en frío, total p50 | 10,2 s | 7,2 s (n=5, 0 fallos) |
| Reapertura, total p50 | 3,4 s | 2,3 s (n=5, 0 fallos) |
| `/dashboard` caliente (HTTP) | 172 ms | 28 ms |
| `/dashboard` tras invalidar | 1010 ms | 147 ms |
| `/vistas` caliente | 168 ms | 12 ms |
| `/vistas` tras invalidar | 1641 ms | 351 ms |
| Cuerpo de `/vistas` | 3229 KB | 853 KB |

**Límites:** las filas «frío» de la API (766 → 41 ms y 1172 → 16 ms) **no son comparables**: ahora la lectura incremental conserva las filas en memoria entre escenarios del mismo proceso, así que ese «frío» ya no lo es. Las variaciones menores del 30 % entre sesiones no demuestran nada (metodologia.md). Sin medir: perfil de CPU ×1/×4 de la web ni 20 000 actividades con las series reales (extrapolado). Las cifras de 20 000 y 5000 de las secciones anteriores siguen siendo las vigentes.

**Revisión de SC-009 a SC-022 (T188):** hecha en `docs/criterios.md` con veredicto por criterio; ninguno se da por cumplido entero salvo lo medido. Defectos propios hallados y corregidos: servidor de fixtures de la medición web, copia JSON de `componer`, formato de cuatro ficheros, puerto de los e2e, y la medición con `tracemalloc` de T201.

**Conciliación (T191, sin marcar hasta cerrar las tareas abiertas):** 164 de 202 tareas marcadas con su evidencia. Las 38 restantes (menos las que se cierran aquí) están en la tabla «Marcado de los bloques A–N»; son decisiones tuyas A1–A8, trabajo de P3 y P5, T180, T185/T186 incompletas y la entrega T040–T042. La auditoría independiente y tu aprobación de cierre (SC-008, SC-023) siguen pendientes.

## Decisiones del propietario A1–A8 (2026-12-12)

A1 P20: **descartado**. A2 RLS: backlog (P38). A3: se admiten `coverage` y `hypothesis` (`backend/requirements-dev.txt`); `ruff`/`mypy`, `pip-audit` y `mutmut` quedan en P39. A4 y A5: backlog (P40, P41). A6: `GET /dashboard` **se conserva**. A7: backlog (P42). A8: backlog del propietario (P43). P3/P5 pendientes: P44.

**Cobertura (T143)**, `coverage run --branch --source=backend/app` sobre pruebas unitarias y de contrato (sin las de integración con PostgreSQL): **75 %** del total (4417 sentencias, 1412 ramas). Servicios de caché, plan, peso, apuntes y dashboard, 100 %; `proyeccion_vistas` 94 %; `garmin_data` 61 % y `sync_service` 0 %, que solo cubren las pruebas de integración. **Propiedades (T144):** `test_propiedades.py`, 3 pruebas con semilla fija, sin fallos.

Las tareas que pasan a backlog se marcan `[X]` con la flecha al pendiente que las recoge: la tarea queda resuelta moviéndola, no hecha.

## Auditoría independiente de Codex (T040, 2026-12-12)

Veredicto `APROBADA CON OBSERVACIONES` sobre el commit `435cabe` (`audit.md`, commit `0ff12b7`): sin riesgo crítico. Observaciones: A-001 y A-002 (históricas, aceptadas), **A-003** (la lectura incremental detecta cambios por `id` y `actualizado`: una modificación SQL directa de `datos` o `detalle` sin tocar `actualizado` sirve datos viejos hasta invalidar la caché o reiniciar; es el mismo límite ya conocido para los pesos, y toda escritura de la aplicación actualiza la marca), **A-004** (rutas personales en tres líneas de dos evidencias: anonimizadas con `<usuario>` en este commit) y **A-005** (filas SC-013, SC-018 y SC-023 de `docs/criterios.md` desactualizadas: corregidas en este commit). Los ajustes de A-004 y A-005 son posteriores al commit auditado, así que el informe necesita renovar la vigencia sobre ese delta antes del cierre (T041).

## Resumen final (T042, 2026-12-12)

- **Cambios:** lectura incremental, detalle compacto guardado al sincronizar (columna `detalle_compacto` y disparador, ya aplicados a la base local tras copia verificada), vistas sin la ficha de cada actividad con sus dos endpoints, conexiones reutilizadas, fallo de sincronización observable, montaje y arranque, copia de seguridad y herramienta de medición. Rama `chore/0096-auditoria-rendimiento`, PR 75.
- **Pruebas:** backend 402, Vitest 94, Playwright 43, tipos, lint y build OK; `comprobar.py ci` 19/19 en copia limpia; cobertura 75 %. Codex repitió 56 pruebas focalizadas.
- **Mediciones (sintéticas, 500 actividades, n=5):** arranque en frío 10,2 → 7,2 s; reapertura 3,4 → 2,3 s; `/vistas` caliente 168 → 12 ms y recalculada 1641 → 351 ms; cuerpo 3229 → 853 KB.
- **Límites:** con 20 000 actividades el arranque en frío (22 s) y la memoria (5,3 GB) no mejoran; las cifras «frío» de la API no son comparables tras la lectura incremental; la lectura con series reales a 20 000 (≈ 11 s) es extrapolada.
- **Riesgos residuales:** A-001 a A-003 de `audit.md`; RLS sin políticas (P38).
- **Backlog:** P38–P44, y lo parcial de P1–P8 (tabla de `spec.md`).
- **Sin hacer:** push del cierre, merge, etiqueta, despliegue y reinicio del dashboard: esperan el «pásalo». La vigencia de `audit.md` sobre el commit de cierre la renueva Codex.
