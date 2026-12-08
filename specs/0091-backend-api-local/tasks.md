# Tareas: Backend único con API y base de datos local

**Entrada**: documentos de diseño de specs/0091-backend-api-local/
**Requisitos previos**: plan.md, spec.md, research.md, data-model.md, contracts/api-v1.md y quickstart.md.
**Pruebas**: la spec requiere pruebas unitarias, integración con base aislada, contratos, privacidad, arquitectura, CI, navegación y paridad offline. No se conectará a la base personal ni a Garmin real durante CI.

## Fase 1: Preparación

**Objetivo**: preparar paquetes y comprobaciones de ubicación.

- [ ] T001 Crear backend/app/cli como paquete y actualizar backend/pyproject.toml para incluir subpaquetes app.* y los comandos de producto.
- [ ] T002 Actualizar las rutas de .claude/rules/python.md y las comprobaciones de comprobar.py para separar módulos backend de herramientas y pruebas fuera de backend.

---

## Fase 2: Base

**Objetivo**: preparar la única conexión local, el esquema y pruebas aisladas.

- [ ] T003 [P] Preparar backend/tests/integration/pg_efimero.py para ejecutar pruebas contra PostgreSQL local temporal en loopback sin acceder a la base personal.
- [ ] T004 [P] Mover db/esquema_supabase.sql y db/*.sql a backend/db/schema.sql y backend/db/migrations/, preservando User.username, Role.name, UserRole.user_id, UserRole.role_id y el resto de entidades de data-model.md.
- [ ] T005 Añadir pruebas de instalación/actualización del esquema local en backend/tests/integration/test_repositories.py; comprobar que no se borran ni recrean tablas con datos.
- [ ] T006 Documentar instalación y actualización local en backend/db/README.md, sin roles PostgreSQL de proveedor remoto ni pasos que recrean o borran tablas.

**Punto de control**: backend solo abre PostgreSQL local y el esquema se instala sin perder filas.

---

## Fase 3: Historia 1 - PostgreSQL local como única base (Prioridad: P1)

**Objetivo**: eliminar selección/fallback de destinos y actualizar la norma de privacidad vigente.

**Prueba independiente**: pruebas de conexión con loopback/remoto y lectura/escritura contra PostgreSQL efímero.

- [ ] T007 [US1] Eliminar fallback, selección de destino, TLS remoto y mensajes del proveedor en backend/app/repositories/connection.py; probar LocalDatabase.url y LocalDatabase.host de data-model.md.
- [ ] T008 [P] [US1] Retirar de backend/db/schema.sql dependencias de roles PostgreSQL externos y adaptar permisos locales, preservando restricciones y sin recrear tablas.
- [ ] T009 [US1] Actualizar .env.example y backend/tests/unit/test_config.py para aceptar GARMIN_DB_URL de loopback y asegurar que la configuración antigua no abre ni selecciona otro destino; cubrir LocalDatabase.url y LocalDatabase.host de data-model.md.
- [ ] T010 [US1] Actualizar el principio II y la versión de .specify/memory/constitution.md de 2.3.0 a 3.0.0 para declarar PostgreSQL local exclusivo; alinear AGENTS.md y .claude/rules/privacidad.md.
- [ ] T011 [US1] Probar error de base local y filtrado por usuario en backend/tests/integration/test_repositories.py; cubrir ContextoUsuario.user_id y no fallback.

**Punto de control**: si PostgreSQL local no responde, se muestra error saneado y no se cambia de base.

---

## Fase 4: Historia 2 - Operar el producto mediante la API (Prioridad: P1)

**Objetivo**: cubrir funciones de producto por API y unificar Notas/Comidas en un flujo.

**Prueba independiente**: pruebas CRUD, errores, seguridad local y aislamiento usando repositorios sintéticos y PostgreSQL efímero.

- [ ] T012 [P] [US2] Completar plan en backend/app/api/v1/plan.py y backend/app/services/plan_service.py para leer, crear, reemplazar y borrar entradas con control de versión; cubrir PlanEntry.seccion, PlanEntry.clave, PlanEntry.datos y PlanHistory.operacion de data-model.md.
- [ ] T013 [P] [US2] Añadir API de peso en backend/app/api/v1/peso.py, backend/app/services/peso_service.py, backend/app/repositories/garmin_data.py y backend/app/schemas/peso.py; cubrir Weight.fecha, Weight.origen, Weight.kg y Weight.user_id de data-model.md.
- [ ] T014 [US2] Añadir API de báscula en backend/app/api/v1/bascula.py, backend/app/services/bascula_service.py, backend/app/repositories/garmin_data.py y backend/app/schemas/bascula.py; cubrir ScaleMeasurement.fecha, ScaleMeasurement.user_id, ScaleMeasurement.peso, ScaleMeasurement.puntuacion, ScaleMeasurement.grasa, ScaleMeasurement.grasa_perder, ScaleMeasurement.agua, ScaleMeasurement.visceral, ScaleMeasurement.osea, ScaleMeasurement.musculo, ScaleMeasurement.proteina, ScaleMeasurement.basal y ScaleMeasurement.edad de data-model.md.
- [ ] T015 [US2] Consolidar Notas en backend/app/api/v1/notas.py, backend/app/services/apuntes_service.py, backend/app/repositories/notas.py y backend/app/schemas/apuntes.py; cubrir Nota.id, Nota.user_id, Nota.fecha, Nota.texto, Nota.creada y Nota.modificada de data-model.md.
- [ ] T016 [US2] Consolidar Comidas en backend/app/api/v1/comidas.py, backend/app/services/apuntes_service.py, backend/app/repositories/comidas.py y backend/app/schemas/apuntes.py; cubrir Comida.id, Comida.user_id, Comida.fecha, Comida.momento, Comida.texto, Comida.creada y Comida.modificada de data-model.md.
- [ ] T017 [US2] Registrar dashboard, vistas, comparación, plan, notas, comidas, peso, báscula y sync en backend/app/api/router.py, backend/app/api/v1/dashboard.py, backend/app/api/v1/vistas.py, backend/app/api/v1/plan.py, backend/app/api/v1/notas.py, backend/app/api/v1/comidas.py, backend/app/api/v1/peso.py, backend/app/api/v1/bascula.py y backend/app/api/v1/sync.py; aplicar contracts/api-v1.md.
- [ ] T018 [US2] Actualizar backend/app/schemas/apuntes.py, plan.py, dashboard.py, backend/app/api/app.py, docs/openapi-v1.json y backend/tests/contract/test_dashboard.py; comprobar límites, errores, privacidad, cabeceras locales y ausencia de rutas SQL/remotas.
- [ ] T019 [US2] Actualizar frontend/src/http/client.js, frontend/src/http/api.js y frontend/src/pages/notas.js para que las operaciones de producto llamen solo la API versionada; probar Notas y Comidas en frontend/tests/http-client.test.js.
- [ ] T020 [US2] Retirar backend/app/api/compat.py cuando ningún cliente consuma /api/*; comprobar que las pantallas usan /api/v1/notas y /api/v1/comidas, sin duplicar validación ni exponer sus textos en logs.

**Punto de control**: la interfaz usa API versionada y Notas no tiene ruta de persistencia paralela.

---

## Fase 5: Historia 3 - Organizar el Python de producto en backend (Prioridad: P1)

**Objetivo**: trasladar implementaciones Python de producto y retirar fachadas de negocio en raíz.

**Prueba independiente**: búsqueda de imports fuera de backend, ejecución de comandos desde lanzadores y comprobación de topología.

- [ ] T021 [US3] Trasladar datos_bd.py a backend/app/cli/datos.py y actualizar imports consumidores y documentación de comandos.
- [ ] T022 [US3] Trasladar plan_bd.py a backend/app/cli/plan.py y asegurar que usa los mismos servicios/repositorios que la API.
- [ ] T023 [US3] Trasladar garmin_login.py y backfill_stats.py a backend/app/cli/garmin_login.py y backend/app/cli/backfill_stats.py; mantener inicio de sesión y backfill como comandos locales.
- [ ] T024 [US3] Trasladar garmin_sync.py y garmin_details.py a backend/app/cli/garmin_sync.py y backend/app/cli/garmin_details.py; integrar backend/app/integrations/garmin_client.py, backend/app/services/sync_service.py y probar persistencia local en backend/tests/integration/test_sync.py.
- [ ] T025 [US3] Integrar coach.py y datos_dashboard.py en backend/app/domain/calculations/resumen.py y backend/app/services/dashboard_service.py; probar equivalencia en backend/tests/golden/test_referencia.py.
- [ ] T026 [US3] Dividir build_dashboard.py entre datos/snapshots en backend/app/services/ y ensamblado/presentación en frontend/; conservar frontend/ensamblar.py en su área.
- [ ] T027 [US3] Sustituir notas_local.py por backend/app/cli/servidor_local.py como launcher de API y frontend estático; eliminar el servidor legacy con SQL directo.
- [ ] T028 [US3] Trasladar dashboard_al_dia.py a backend/app/cli/dashboard_al_dia.py y actualizar invocaciones para usar comandos backend sin operaciones destructivas de Git.
- [ ] T029 [US3] Actualizar imports de comprobar.py, backend/tests/, frontend/tests/, Actualizar dashboard.bat, Abrir dashboard.bat y run_sync.bat; retirar backfill_stats.py, build_dashboard.py, coach.py, datos_bd.py, datos_dashboard.py, garmin_details.py, garmin_login.py, garmin_sync.py, notas_local.py, plan_bd.py y dashboard_al_dia.py de la raíz.

**Punto de control**: la raíz ya no contiene implementación Python de producto.

---

## Fase 6: Historia 4 - Mantener interfaz, lanzadores y salidas offline (Prioridad: P2)

**Objetivo**: conservar el dashboard y apps, con datos generados desde la base local y web conectada por API.

**Prueba independiente**: arranque cotidiano, navegación web en escritorio/móvil y lectura de snapshots sintéticos.

- [ ] T030 [P] [US4] Actualizar frontend/src/app.js, frontend/src/http/client.js, frontend/src/http/api.js y frontend/serve.py para operar con backend en 5182 y frontend en 5180, sin SQL ni cálculos de producción.
- [ ] T031 [US4] Actualizar backend/app/services/snapshot_service.py, backend/app/services/watch_snapshot.py y backend/app/integrations/snapshot_files.py para derivar OfflineSnapshot.version, OfflineSnapshot.generated_at, WatchSnapshot.version y WatchSnapshot.generated_at de datos locales.
- [ ] T032 [US4] Actualizar pruebas de paridad de Cordova, Android y Connect IQ en backend/tests/integration/test_snapshots.py, frontend/tests/ y android/paridad.json con fixtures locales.
- [ ] T033 [US4] Actualizar Abrir dashboard.bat, Actualizar dashboard.bat y run_sync.bat para llamar backend/app/cli y conservar el arranque/parada documentado.
- [ ] T034 [US4] Actualizar README.md, CLAUDE.md, AGENTS.md, ARQUITECTURA.md y reglas activas para describir solo PostgreSQL local, la API y las ubicaciones nuevas; conservar specs cerradas como historial.
- [ ] T035 [US4] Actualizar docs/fuente/ficheros.json, docs/fuente/historial.json, docs/criterios.md y CHANGELOG.md; regenerar docs/ingenieria-inversa.html con docs/generar.py.
- [ ] T036 [US4] Actualizar comprobar.py, .github/workflows/ci.yml, backend/tests/unit/test_architecture.py y backend/tests/unit/test_topologia.py para validar ubicación, API y ausencia de conexión remota activa.
- [ ] T037 [US4] Actualizar specs/README.md al cerrar la spec 0091 con el estado del producto y la nueva arquitectura.

**Punto de control**: los lanzadores siguen funcionando y todas las salidas usan datos de la base local.

---

## Fase 7: Registro y cierre (fija)

**Objetivo**: verificar el cambio, actualizar documentación y cerrar la spec.

- [ ] T038 Ejecutar comprobar.py coherencia, contrato, topologia, reglas, servidor y CI; las pruebas omitidas deben llevar motivo.
- [ ] T039 Ejecutar backend/app/cli/generar_dashboard.py para regenerar dashboard y snapshots sin sincronizar con Garmin real; usar solo base temporal o fixtures.
- [ ] T040 Revisar frontend/tests/dashboard-regression.js y frontend/tests/offline-regression.js en navegador de escritorio y 375 px, tema claro/oscuro, consola sin errores ni scroll horizontal.
- [ ] T041 Ejecutar backend/tests/unit/test_config.py, backend/tests/integration/test_repositories.py, backend/tests/integration/test_sync.py, backend/tests/contract/test_dashboard.py, backend/tests/contract/test_openapi.py, backend/tests/golden/test_referencia.py, backend/tests/performance/test_local_latency.py y frontend/tests/dashboard-regression.js, offline-regression.js y http-client.test.js con fixtures; no marcar no ejecutado como superado.
- [ ] T042 Actualizar ARQUITECTURA.md con el mapa final de procesos, módulos, rutas, API, lanzadores y flujos de datos.
- [ ] T043 Verificar docs/fuente/ficheros.json, docs/fuente/historial.json y docs/ingenieria-inversa.html con comprobar.py docs después de la regeneración.
- [ ] T044 Revisar pendientes de specs/0091-backend-api-local/spec.md; no reescribir specs históricas cerradas.
- [ ] T045 Confirmar spec cerrada, todas las tareas verificadas, aprobaciones registradas y cierre válido con comprobar.py specs.
- [ ] T046 Comprobar git status, git diff --check, core.hooksPath y rama; entregar lista de cambios, commits y verificaciones.


---

## Dependencias y orden

- Preparación: sin dependencias.
- Base: tras preparación; bloquea historias.
- US1: tras la base.
- US2: tras US1.
- US3: tras US2 para retirar fachadas sin consumidores legacy.
- US4: tras US2 y US3.
- Registro y cierre: después de todas las historias.

## Paralelismo y estrategia

- En la base pueden avanzar en paralelo la validación del host y el traslado de SQL; las pruebas se integran después.
- En US2, plan, peso y báscula pueden trabajarse en módulos distintos; Notas y Comidas comparten servicio.
- En US3, comandos Garmin en archivos distintos pueden avanzar en paralelo; builder y launcher requieren secuencia.
- MVP: US1 y US2; traslado de comandos, snapshots y retirada de legacy completan la reorganización.
- No comienza la implementación hasta la aprobación del plan.
