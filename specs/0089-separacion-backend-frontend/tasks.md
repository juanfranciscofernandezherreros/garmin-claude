# Tareas: Separacion de backend y frontend

**Entrada**: documentos de diseno de `specs/0089-separacion-backend-frontend/`

**Requisitos previos**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/`, `quickstart.md` e `implementation-decisions.md`.

**Pruebas**: unitarias, integracion, contratos HTTP, regresion visual y las comprobaciones de `comprobar.py`.

**Organizacion**: tareas agrupadas por historia. Se marcan `[X]` solo despues de verificarlas.

## Fase 1: Preparacion

- [X] T001 Leer `implementation-decisions.md` y crear `backend/pyproject.toml`, `backend/requirements.lock`, `backend/app/` y `frontend/src/` con las dependencias y rangos fijados en ese documento.
- [X] T002 [P] Crear fixtures anonimizados en `backend/tests/fixtures/` para dashboard, plan, actividades, notas, comidas, sincronizacion y snapshots.
- [X] T003 [P] Crear la matriz de salidas y contratos de referencia en `backend/tests/fixtures/README.md` y `frontend/tests/README.md`, enlazando FR-017 y SC-004.
- [X] T004 [P] Documentar en `backend/README.md` el arranque local, privacidad y ausencia de acceso directo desde frontend.

## Fase 2: Base (bloquea las historias)

- [X] T005 Crear `backend/app/config/settings.py` y `backend/app/config/logging.py` para entorno, loopback/TLS, limites y logs sin secretos.
- [X] T006 Crear `backend/app/schemas/errors.py`, `backend/app/api/errors.py` y `backend/app/api/security.py` para `ApiError`, validacion uniforme, host/origen y respuestas seguras.
- [X] T007 Crear `backend/app/domain/ports.py` con puertos de repositorio, Garmin, reloj y snapshots; el dominio no importara FastAPI, pg8000 ni frontend.
- [X] T008 Crear `backend/app/repositories/connection.py` y `backend/app/repositories/user_context.py` reutilizando `plan_bd.py`/`datos_bd.py` y filtrando por `ContextoUsuario.user_id` (ver `data-model.md`, campo canonico `ContextoUsuario.user_id`).
- [X] T009 Crear `backend/app/domain/entities.py` y `backend/app/schemas/common.py` para las entidades de `data-model.md`: Actividad, RegistroDiario, Metrica, PesoBascula, Plan, Nota, Comida, Sincronizacion y Snapshot.
- [X] T010 [P] Crear pruebas unitarias de configuracion y errores en `backend/tests/unit/test_config.py` y `backend/tests/unit/test_errors.py` sin servicios reales.
- [X] T011 Crear pruebas de aislamiento de dependencias en `backend/tests/unit/test_architecture.py` y deteccion de ciclos.
- [X] T012 Ejecutar el quickstart estatico y adaptar `comprobar.py` solo para detectar la nueva topologia. Hecho el 2026-12-08: `specs`, `reglas`, `topologia` y `git diff --check` en OK; `git` falla solo por el `core.hooksPath` que impone el worktree y `docs` queda con el desfase conocido hasta T048.

**Punto de control**: base lista; empiezan las historias.

## Fase 3: Historia 1 - Dashboard conectado y mismo comportamiento (Prioridad: P1) - MVP

**Objetivo**: entregar `/api/v1/dashboard` y el frontend independiente con las diez pestanas.

**Prueba independiente**: fixtures, contrato HTTP y recorrido en escritorio/375 px, claro/oscuro, comparado con la referencia.

- [X] T013 [P] [US1] Crear `backend/app/schemas/dashboard.py` con `DashboardResponse`, `Snapshot` y metadatos de sincronizacion (ver `data-model.md`, campos canonicos `Snapshot.version` y `Snapshot.generated_at`).
- [X] T014 [P] [US1] Crear `backend/app/repositories/garmin_data.py` y `backend/app/repositories/training_plan.py` trasladando lecturas actuales sin cambiar SQL, usuario ni upserts.
- [X] T015 [US1] Crear `backend/app/domain/calculations/` para trasladar calculos de `datos_dashboard.py`, `coach.py`, `ui/plan.js`, `ui/agenda.js`, `ui/forma.js`, `ui/salud.js`, `ui/actividad.js`, `ui/nutricion.js`, `ui/peso.js`, `ui/resumen.js`, `ui/comparar.js` y `ui/articulos.js`, cubriendo entidades de `data-model.md` con pruebas unitarias. Hecho el 2026-12-08 con equivalencia contra el código original; los textos del entrenador siguen en `coach.py`.
- [X] T016 [US1] Crear `backend/app/services/dashboard_service.py` para componer datos, plan y calculos en `DashboardResponse` sin importar presentacion. Hecho el 2026-12-08; corrige `data` a lista en el esquema y el fixture, porque `D` es una lista (decisiones §5).
- [X] T017 [US1] Crear `backend/app/api/v1/dashboard.py`, `notas.py`, `comidas.py` y `backend/app/api/router.py` con dashboard, health, notas y comidas de `contracts/api-v1.md`. Hecho el 2026-12-08; `plan` y `sync` van en T028 y Swagger en T041.
- [X] T018 [P] [US1] Crear `frontend/src/http/client.js` y `frontend/src/http/api.js` para consumir exclusivamente `/api/v1/`, normalizar errores y soportar operaciones de notas y comidas.
- [X] T019 [P] [US1] Trasladar `ui/mobile.css`, `ui/mobile.js` y la plantilla de `build_dashboard.py` a `frontend/src/styles/`, `frontend/src/components/` y `frontend/src/pages/` conservando pestanas y tema. Los calculos de `ui/*.js` se reutilizan sin copiarlos (transitorio, `implementation-decisions.md` §6).
- [X] T020 [US1] Crear `frontend/src/app.js`, `frontend/src/pages/dashboard.js`, `notas.js` y `comidas.js` para renderizar `DashboardResponse` y operaciones de notas/comidas sin calculos nuevos en el frontend (solo los transitorios de `ui/*.js`) ni acceso a base/Garmin.
- [X] T021 [US1] Adaptar `notas_local.py`, `serve.py`, `Abrir dashboard.bat`, `Actualizar dashboard.bat`, `dashboard_al_dia.py` y `build_dashboard.py` como fachadas/orquestadores: backend en 5182, frontend estatico en 5180, cierre de ambos procesos, delegacion al servicio nuevo y rollback mediante `GARMIN_LEGACY_DASHBOARD=1`. El camino nuevo no pasa a ser el predeterminado hasta que sincronizar funcione en el (T028); hasta entonces se activa con `GARMIN_LEGACY_DASHBOARD=0`.
- [X] T022 [US1] Crear `backend/tests/contract/test_dashboard.py` para dashboard, notas y comidas, con rutas, errores, ausencia de secretos y equivalencia con fixtures. Hecho el 2026-12-08 junto a T017; llama a la aplicación ASGI sin cliente HTTP añadido.
- [X] T023 [US1] Crear `frontend/tests/dashboard-regression.js` y adaptar `comprobar_navegador.js` para diez pestanas, notas/comidas, los puertos 5180/5182, escritorio, 375 px, claro/oscuro, consola y scroll.
- [X] T024 [US1] Ejecutar SC-001, SC-002, SC-004 y SC-008; no cerrar US1 hasta conservar rollback. Ejecutados el 2026-12-08 con datos inventados: SC-001 OK; SC-004 OK (diez pestanas con el mismo texto que la pagina anterior); SC-008 OK en la web conectada (la instantanea sin conexion de las apps llega con T034-T039); SC-002 PARCIAL: estan documentadas y probadas health, dashboard, notas y comidas, faltan plan y sync (T028, T032), `/api/v1/docs` y los errores en el OpenAPI generado, que ademas describe el 422 con otra forma que `ApiError` (T041, T045; se repite en T047). Vuelta atras comprobada: `dashboard`, `navegador` y `servidor` en OK con la pagina de siempre.

## Fase 4: Historia 2 - Sincronizacion y plan centralizados (Prioridad: P1)

**Objetivo**: mover Garmin, persistencia y plan a servicios manteniendo comandos y reglas.

**Prueba independiente**: Garmin falso, PostgreSQL aislado, dos sincronizaciones repetidas y operaciones de plan con historial.

- [X] T025 [P] [US2] Crear `backend/app/integrations/garmin_client.py` y `backend/app/integrations/garmin_auth.py` encapsulando `garminconnect` y `.garmin_tokens` sin exponerlos a HTTP. Hecho el 2026-12-08.
- [X] T026 [US2] Crear `backend/app/services/sync_service.py` trasladando `garmin_sync.py` y `garmin_details.py`, incluidas pausas, huecos, errores parciales, idempotencia y borrado protegido. Hecho el 2026-12-08; las pruebas de T031 se escribieron antes de moverlo y pasan igual despues.
- [X] T027 [US2] Crear `backend/app/services/plan_service.py` trasladando validacion, resolucion e historial de `plan_bd.py` (ver `data-model.md`, campos canonicos `Plan.carreras`, `Plan.semanas`, `Plan.detalle`, `Plan.dias` y `Plan.textos`). Hecho el 2026-12-08: la forma del plan en `domain/plan_formato.py`; la version es la huella del plan sin resolver (sin cambios en la base) y el historial lo sigue escribiendo la base.
- [X] T028 [US2] Crear `backend/app/api/v1/plan.py` y `backend/app/api/v1/sync.py` sin permitir borrados o escrituras Garmin no confirmadas. Hecho el 2026-12-08: `PATCH` cambia una entrada y no borra; `POST /sync` no admite ningun dato, lanza los dos programas de siempre y responde 409, 503 o solo recuentos. Probado con ejecutor falso; no se ha sincronizado con Garmin. La web de siempre sigue siendo la predeterminada.
- [X] T029 [P] [US2] Adaptar `datos_bd.py`, `plan_bd.py`, `garmin_sync.py`, `garmin_details.py` y `garmin_login.py` para delegar conservando CLI, mensajes y codigos. Hecho el 2026-12-08: los cinco scripts delegan con la misma linea de ordenes, mensajes y codigos. `garmin_login.py` solo se ha comprobado en sintaxis (es interactivo y llama a Garmin).
- [X] T030 [US2] Crear `backend/tests/integration/test_repositories.py` con PostgreSQL aislado o doble para usuario, upserts, plan, notas, comidas, peso y transacciones (ver `data-model.md`, campos canonicos `Nota.texto`, `Comida.texto` y `PesoBascula.fecha`). Hecho el 2026-12-08 con un PostgreSQL 19 desechable (`tests/integration/pg_efimero.py`); se omite donde no esten sus programas, CI incluido.
- [X] T031 [US2] Crear `backend/tests/integration/test_sync.py` con Garmin falso para nuevas, cambiadas, repasadas, huecos, errores y borrados protegidos. Hecho el 2026-12-08; `garminconnect` se sustituye entero por uno falso.
- [X] T032 [US2] Crear `backend/tests/contract/test_plan_sync.py` para rutas, codigos, validacion, concurrencia y ausencia de secretos. Hecho el 2026-12-08; plan en memoria y ejecutor falso, y la concurrencia ademas contra la base desechable.
- [X] T033 [US2] Ejecutar SC-003 y SC-005 contra PostgreSQL local y doble de Supabase sin leer datos reales; documentar omisiones. Ejecutado el 2026-12-08 con datos inventados. SC-005 OK: repetir no duplica, reintenta los apartados que faltan y la conexion caida, conserva las borradas salvo peticion expresa y solo llama a lecturas de Garmin. SC-003 PARCIAL: mismas pruebas en OK antes y despues del traslado contra PostgreSQL desechable con el esquema de Supabase, y seleccion de base y TLS con `pg8000` falso; NO se ha comparado contra el Supabase real ni la base local del usuario.

## Fase 5: Historia 3 - Offline, Cordova, Android y Connect IQ (Prioridad: P1)

**Objetivo**: derivar snapshots desde backend y conservar paridad y restricciones offline.

**Prueba independiente**: snapshots de fixtures, web/Cordova/Android sin red y Connect IQ sin permisos de red.

- [X] T034 [US3] Crear `backend/app/services/snapshot_service.py` y exportadores para `OfflineSnapshot` y `WatchSnapshot` (ver `data-model.md`, campos canonicos `Snapshot.version`, `OfflineSnapshot.version` y `WatchSnapshot.version`). Hecho el 2026-12-08: `OfflineSnapshot` es `datos.json` (version 15) y `WatchSnapshot` los JSON del reloj (version 1), con el mismo formato de antes; comparados con los anteriores sobre datos inventados (contenido igual y, en el reloj, mismos bytes).
- [X] T035 [US3] Adaptar `build_dashboard.py` y `ui/exportar_app.js` para consumir snapshots y mantener artefactos generados ignorados. Hecho el 2026-12-08: por el camino nuevo (`GARMIN_LEGACY_DASHBOARD=0`) `datos.json` lo calcula el backend; `ui/exportar_app.js` no se ha modificado y sigue en el camino de siempre y como referencia de la comparacion.
- [X] T036 [P] [US3] Adaptar `apk/compilar.ps1`, `apk/config.xml` y la comprobacion `comprobar.py apk` para empaquetar el snapshot sin introducir red ni rutas de base de datos. Hecho el 2026-12-08: `comprobar.py apk` rechaza el cliente de la API y las cadenas de conexion; `apk/compilar.ps1` y `config.xml` no han necesitado cambios. APK no compilada.
- [X] T037 [P] [US3] Adaptar `android/app/src/main/java/com/misentrenamientos/nativa/datos/Datos.kt`, `android/app/src/main/java/com/misentrenamientos/nativa/ui/App.kt`, `android/app/src/main/java/com/misentrenamientos/nativa/ui/ActividadPantalla.kt`, `android/app/src/main/java/com/misentrenamientos/nativa/ui/AgendaPantalla.kt`, `android/app/src/main/java/com/misentrenamientos/nativa/ui/Comun.kt`, `android/app/src/main/java/com/misentrenamientos/nativa/ui/FichaActividad.kt`, `android/app/src/main/java/com/misentrenamientos/nativa/ui/FichaDia.kt`, `android/app/src/main/java/com/misentrenamientos/nativa/ui/FormaPantalla.kt`, `android/app/src/main/java/com/misentrenamientos/nativa/ui/Graficas.kt`, `android/app/src/main/java/com/misentrenamientos/nativa/ui/HoyPantalla.kt`, `android/app/src/main/java/com/misentrenamientos/nativa/ui/NotasPantalla.kt`, `android/app/src/main/java/com/misentrenamientos/nativa/ui/NutricionPantalla.kt`, `android/app/src/main/java/com/misentrenamientos/nativa/ui/PlanPantalla.kt`, `android/app/src/main/java/com/misentrenamientos/nativa/ui/ResumenPantalla.kt`, `android/app/src/main/java/com/misentrenamientos/nativa/ui/Tema.kt` y `android/paridad.json` para pintar snapshots sin recalcular el plan ni añadir Internet. Hecho el 2026-12-08: instantanea version 16; km por semana, tarjeta de hoy o manana y porcentajes (pasos y zonas) los calcula `domain/calculations/instantanea.py` por los dos caminos. En Kotlin quedan, a proposito, las cuentas que dependen de la fecha del movil (dias que faltan, proxima carrera y semana en curso) y las escalas de dibujo. De paso se arregla una cadena partida de `PlanPantalla.kt` que impedia compilar desde la spec 0062. Compilada con datos inventados; sin instalar ni probar en un dispositivo.
- [X] T038 [P] [US3] Adaptar `connectiq/source/App.mc`, `Datos.mc`, `Fechas.mc`, `Pantallas.mc`, `VistaRapida.mc`, `VistaTexto.mc`, `connectiq/manifest.xml` y `connectiq/compilar.ps1` para snapshot reducido, permisos vacios y limites de tamano. Hecho el 2026-12-08: el codigo Monkey C y el manifiesto no han cambiado (mismos datos, sin permisos ni red); `compilar.ps1` rechaza datos de otra version. No compilado: falta el SDK de Connect IQ en este equipo.
- [X] T039 [US3] Crear `backend/tests/integration/test_snapshots.py` y `frontend/tests/offline-regression.js` para version, secretos, nulos, offline y compatibilidad. Hecho el 2026-12-08: `test_snapshots.py` y `offline-regression.js` en OK.
- [ ] T040 [US3] Ejecutar `comprobar.py apk`, `android`, `connectiq`, `dashboard` y `navegador`, y demostrar SC-007/SC-008. PARCIAL (2026-12-08): `apk`, `android`, `connectiq`, `dashboard` y `navegador` en OK por los dos caminos con datos inventados; SC-008 OK (pagina sin conexion en el navegador). SC-007 parcial: la app nativa compila (2026-12-08, datos inventados, sin instalar); faltan la APK de Cordova y el reloj (no hay SDK de Connect IQ en este equipo).

## Fase 6: Historia 4 - API evolutiva y futuras integraciones (Prioridad: P2)

**Objetivo**: consolidar OpenAPI generado, compatibilidad temporal, limites MCP y mantenibilidad.

**Prueba independiente**: generar OpenAPI, comparar rutas antiguas/nuevas y verificar la frontera de integraciones.

- [X] T041 [P] [US4] Configurar `backend/app/api/app.py` para OpenAPI/Swagger, tags, versionado y rutas documentadas. Hecho el 2026-12-08: `api/app.py` describe la API (la aplicacion la sigue creando `main.py`, decisiones §3); Swagger local en `/api/v1/docs` y todos los errores como `ApiError`. La pagina no pide `X-Notas` (no lleva datos) y desde ella no se puede escribir (origen no permitido). Vista en el navegador, escritorio y 375 px, sin errores.
- [X] T042 [US4] Crear `backend/app/api/compat.py` para delegar rutas antiguas sin duplicar logica. Hecho el 2026-12-08: `/api/datos`, `notas`, `comidas`, `sincronizar`, `openapi.json` y `docs` con las formas de siempre y las defensas nuevas; la sincronizacion responde 503 donde la antigua daba 502 o 504.
- [ ] T043 [US4] Sustituir gradualmente `docs/openapi.json` y rutas manuales de `notas_local.py` por contrato generado, manteniendo comparacion. PARCIAL (2026-12-08): contrato generado en `docs/openapi-v1.json` y `comprobar.py contrato` lo compara con la API y con las rutas de `notas_local.py`. `docs/openapi.json` y las rutas manuales siguen: son las del camino predeterminado y su retirada necesita la aprobacion del propietario (decisiones §9).
- [X] T044 [P] [US4] Crear `backend/app/integrations/mcp_boundary.py` como puerto documentado, sin implementar herramientas MCP. Hecho el 2026-12-08: protocolo de solo lectura; nada lo importa.
- [X] T045 [US4] Crear `backend/tests/contract/test_openapi.py` y `backend/tests/unit/test_compat.py` para rutas, esquemas, errores y aislamiento. Hecho el 2026-12-08.
- [X] T046 [US4] Adaptar `.github/workflows/ci.yml`, `ci/requirements.txt` y `comprobar.py ci` para backend, contratos y regresion sin credenciales, datos reales, sincronizacion ni Docker. Hecho el 2026-12-08: matriz con `topologia`, `backend`, `contrato-api` y `frontend` obligatorias y `regresion` omitida con motivo; `ci/requirements.txt` instala `backend/requirements.lock`; `ci.yml` sin cambios. Probada en un clon limpio en Windows; no ejecutada en GitHub ni instalado el lock en Linux.
- [X] T047 [US4] Ejecutar SC-002, SC-006 y SC-010 y documentar resultados antes de retirar duplicidades. Ejecutado el 2026-12-08. SC-002 OK: las rutas del contrato coinciden con el OpenAPI generado y las 13 operaciones tienen exito, proteccion o validacion y error. SC-006 PARCIAL: en un clon limpio, 17 de 18 obligatorias en OK y las opcionales OMITIDAS con motivo; falla `docs` hasta T048 y la CI de GitHub no se ha ejecutado. SC-010 OK en la estructura: rutas e integracion nuevas sin tocar `frontend/`; la duplicidad transitoria con `ui/*.js` dura hasta T058.

## Fase 6b: El frontend deja de calcular (segundo paso del traslado)

**Objetivo**: cumplir FR-007 en el frontend web. Va despues de T024 y antes del cierre.

- [X] T056 [US1] Inventariar los calculos de `ui/*.js` que usa el frontend y ampliar `contracts/api-v1.md` e `implementation-decisions.md` §5 con las vistas calculadas y las consultas de filtros y comparacion; requiere la aprobacion del propietario antes de T057. Hecho el 2026-12-08: aprobado por el propietario con las tres opciones recomendadas.
- [X] T057 [US1] Entregar esas vistas desde `backend/app/services/` y `backend/app/api/v1/` con pruebas de equivalencia y de contrato. Hecho el 2026-12-08: `GET /api/v1/vistas` y `/comparacion` sobre los calculos que ya habia; Peso, Articulos, coherencia y todas las parejas de comparacion, iguales que `ui/*.js` con datos inventados. De paso, un bloque de articulo sin `tipo` ya no falla. Por confirmar antes de T058: `avisoComparar` depende de la lista filtrada y no de la pareja, asi que no va en `/comparacion`.
- [X] T058 [US1] Hacer que el frontend pinte las vistas de la API, quitar el uso de calculos de `ui/*.js`, hacer que `comprobar.py topologia` lo impida y repetir T023-T024. Hecho el 2026-12-08 con datos inventados: la pagina predeterminada, la de la APK y la conectada pintan las vistas; de `ui/` solo van formato, tipos, notas, comidas y comparar (sin conexion). Pantallas, fichas, calendarios y comparaciones con el mismo texto que antes (337 pasos; cambian solo los anchos de las barras de zonas, ahora redondeados). Regresiones conectada y sin conexion en OK, 195 pruebas del backend. Sin probar con datos reales ni en un dispositivo.

## Fase 7: Pulido y cierre transversal

- [X] T048 [P] Actualizar `ARQUITECTURA.md`, `README.md`, `.claude/rules/privacidad.md` y `docs/fuente/`; regenerar HTML solo mediante `docs/generar.py`.
- [X] T049 [P] Actualizar `CHANGELOG.md` y `docs/criterios.md` con FR/SC, ficheros, pruebas y resultados sin datos personales.
- [X] T050 Ejecutar prueba de rollback documentada en `quickstart.md` y comprobar fachadas antiguas.
- [ ] T051 Ejecutar `comprobar.py coherencia`, `plan`, `dashboard`, `servidor`, `docs`, `specs`, `reglas`, `git` y `ci`; dejar cada resultado como OK u OMITIDA con motivo. PARCIAL (2026-12-08): `dashboard`, `servidor`, `docs`, `specs`, `reglas`, `topologia` y `contrato` en OK; `coherencia` en OK dentro de `ci` con el plan ficticio; `plan` OMITIDA (la copia de trabajo no tiene `.env`); `git` en ERROR por el `core.hooksPath` absoluto de la copia (0089/P9), también dentro de `ci`.
- [ ] T052 Regenerar dashboard con `build_dashboard.py` sin sincronizar Garmin y revisar diez pestanas en escritorio, 375 px, claro/oscuro y consola. PARCIAL (2026-12-08): las diez pestañas revisadas en escritorio, 375 px, claro, oscuro y consola con datos inventados; falta regenerar con los datos reales, que solo puede hacerse en la carpeta principal tras el «pásalo».
- [X] T053 Revisar pendientes en `spec.md`, actualizar backlogs citados y preparar `handoff.md` para Claude Code.
- [X] T054 Crear `backend/tests/performance/test_local_latency.py` para verificar SC-011: `GET /api/v1/health` por debajo de 100 ms y `GET /api/v1/dashboard` por debajo de 2 s con fixtures; bloquear la retirada si hay una regresion superior al 20 por ciento.
- [ ] T055 Cambiar `spec.md` a `cerrada` solo despues de implementar, verificar y documentar todas las tareas; no se ejecuta en planificacion.

## Dependencias y orden

- T001 primero; T002-T004 pueden ir en paralelo.
- T005-T012 siguen a preparacion y bloquean historias.
- US1 T013-T024 es el MVP y depende de la base.
- US2 T025-T033 depende de la base; T025 y T027 pueden empezar en paralelo con US1.
- US3 T034-T040 depende de DTOs US1 y servicios de plan US2.
- US4 T041-T047 depende de routers y contratos US1/US2.
- T056-T058 siguen a T024, en ese orden, y preceden a T048-T055.
- T048-T055 siguen a todas las historias; T054 requiere backend y fixtures terminados y precede al cierre T055.

## Paralelizacion

- Preparacion: T002, T003 y T004.
- Base: T010 y T011 despues de T005-T009.
- US1: T013/T014, T018/T019 y T022/T023.
- US2: T025 y T027; despues T030 y T031.
- US3: T036, T037 y T038 despues de T034-T035.
- US4: T041, T044 y pruebas iniciales.
- Pulido: T048 y T049 antes de T051-T054; T055 es el cierre final.

## Estrategia de implementacion

El MVP es US1: backend de lectura, `/api/v1/dashboard`, frontend conectado y regresion de diez pestanas, manteniendo rollback. Despues se incorporan sincronizacion/plan, snapshots offline, contrato evolutivo y retirada de duplicidades. Cada fase se verifica y commitea; push, PR, merge y despliegue requieren el "pasalo" del usuario.
