# Tareas: Modernización integral del frontend

**Entrada**: documentos de diseño de `specs/0093-modernizacion-frontend/`

**Requisitos previos**: `spec.md`, `plan.md` aprobado, `research.md`, `quickstart.md`. No se prevén `data-model.md` ni `contracts/`: no hay cambio de almacenamiento ni de API aprobado.

**Pruebas**: requeridas por la spec y la constitución. Solo usar fixtures inventados, API simulada o infraestructura de pruebas controlada; no abrir datos personales, no sincronizar ni escribir en Garmin.

**Aprobaciones**: spec y plan aprobados el 2026-12-08. La ejecución de estas tareas aún requiere autorización de implementación conforme a `AGENTS.md`.

## Formato

- **[P]** identifica tareas en ficheros distintos, independientes y paralelizables.
- **[USn]** enlaza el trabajo con la historia correspondiente de `spec.md`.
- Cada tarea que implemente o verifique funcionalidad enumera los ficheros de entrada/salida principales.
- Una tarea se marca `[X]` solo cuando su comprobación está ejecutada y la evidencia registrada.

## Fase 1: Preparación y referencia

**Objetivo**: confirmar inventario, consumidores y referencia reproducible antes de tocar interfaz de producción.

- [ ] T001 Auditar las diez pestañas, vistas, controles, formularios, filtros, ordenaciones, gráficas, peticiones, modelos OpenAPI y estados vigentes; completar `specs/0093-modernizacion-frontend/inventario-funcional.md` con ruta origen y capacidad observable.
- [ ] T002 [P] Inventariar consumidores de `ui/`, ensamblador, scripts y HTML en Cordova, Android, Connect IQ, snapshots, pruebas, lanzadores y workflows; registrar referencias en `specs/0093-modernizacion-frontend/matriz-impacto.md` sin abrir archivos con datos reales.
- [ ] T003 Crear fixtures sintéticos mínimos y completos derivados de respuestas de prueba del backend en `frontend/tests/fixtures/`; verificar que no contienen datos reales, credenciales ni textos personales.
- [ ] T004 [P] Capturar referencia visual con fixtures sintéticos para diez pestañas, detalles, formularios, tablas, calendario y gráficas, tema claro/oscuro y tamaños 375 px/tableta/escritorio; guardar catálogo y procedimiento en `frontend/tests/visual/README.md` y capturas no sensibles en `frontend/tests/visual/referencias/`.
- [ ] T005 Medir antes de migrar cinco ejecuciones comparables por flujo principal (arranque, carga, cambio de pestaña, gráfica, filtrado), peticiones, recursos, memoria móvil y tiempo de build con `frontend/tests/performance/`; registrar entorno, mediana y artefactos en `specs/0093-modernizacion-frontend/evidencias/rendimiento-inicial.md`.
- [ ] T006 Documentar los flujos actuales de build/servidor/API/snapshot/Cordova y el contrato local real en `specs/0093-modernizacion-frontend/inventario-funcional.md`, inspeccionando `frontend/ensamblar.py`, `frontend/serve.py`, `backend/app/cli/generar_dashboard.py`, `backend/app/cli/servidor_local.py` y OpenAPI sin leer snapshots reales.

**Punto de control**: 100 % de funcionalidades y consumidores detectados; fixtures/capturas sintéticos; baseline repetible; ninguna capacidad migrada todavía.

---

## Fase 2: Base de desarrollo y datos

**Objetivo**: construir infraestructura reproducible y probar los límites de contrato, caché y salida offline antes de migrar páginas.

- [ ] T007 Crear el proyecto React/Vite en `frontend/` con `package.json`, `package-lock.json`, `index.html`, `vite.config.ts`, `tsconfig.json` strict, `tsconfig.app.json` y `src/main.tsx`; definir Node 24 en `.nvmrc` o el mecanismo de versión adoptado y validar `npm ci` en Windows y CI.
- [ ] T008 Configurar Tailwind 4, shadcn/ui, Radix cuando corresponda, Lucide, ESLint y Prettier en `frontend/`; definir scripts `typecheck`, `lint`, `format:check`, `dev`, `build` y `test` sin desactivar reglas estrictas.
- [ ] T009 [P] Configurar Vitest, React Testing Library, jsdom y fixtures compartidos en `frontend/vitest.config.ts`, `frontend/src/test/` y `frontend/tests/unit/`; demostrar montaje de React con providers de prueba.
- [ ] T010 [P] Configurar Playwright y axe-core para Chromium en Windows/CI, base de fixtures y servidor de pruebas local en `frontend/playwright.config.ts`, `frontend/tests/e2e/` y `frontend/tests/visual/`; no apuntar a servicios Garmin ni a la base personal.
- [ ] T011 Generar tipos TypeScript desde el OpenAPI actual de FastAPI mediante `openapi-typescript` a `frontend/src/api/generated/schema.d.ts`; añadir comando reproducible y comprobación de diff contra `docs/openapi-v1.json` en `frontend/package.json`.
- [ ] T012 Implementar cliente tipado `openapi-fetch`, configuración de `X-Notas`, base URL loopback y parseo uniforme de errores sin registrar payloads sensibles en `frontend/src/api/client.ts`, `frontend/src/api/errors.ts` y `frontend/src/api/queryKeys.ts`.
- [ ] T013 Implementar adaptador de ETag/If-None-Match para TanStack Query en `frontend/src/api/etagCache.ts`; almacenar respuesta y validador por recurso, reutilizar cuerpo cacheado ante 304 y cubrir 304 con caché vacía, caché poblada, 200 y revalidación en `frontend/tests/integration/api/etagCache.test.ts`.
- [ ] T014 Implementar proveedores conectados y de snapshot con contrato de presentación compartido en `frontend/src/data/`; pasar AbortSignal, diferenciar backend/base de datos/red/validación/conflicto/no sincronizado/desactualizado/sincronizando/offline y desactivar mutaciones offline; verificar casos en `frontend/tests/integration/data/`.
- [ ] T015 [P] Probar técnicamente el artefacto autocontenido React con script clásico y CSS inline en navegador real desde `file://`; definir empaquetado y serialización segura de snapshot en `frontend/scripts/`, `frontend/vite.config.ts` y `frontend/tests/e2e/offline-build.spec.ts`; registrar tamaño, rutas y límites en `specs/0093-modernizacion-frontend/evidencias/prueba-offline-inicial.md`.
- [ ] T016 Integrar proveedores, QueryClient, router, tema y configuración local en `frontend/src/app/providers.tsx`, `frontend/src/app/router.tsx`, `frontend/src/app/config.ts` y `frontend/src/app/App.tsx`; probar navegación y que el cambio de pestaña no active sync ni consultas duplicadas en `frontend/tests/integration/app/`.

**Punto de control**: `npm ci`, TypeScript strict, lint, formato y pruebas base pasan; tipos corresponden a OpenAPI; pruebas ETag/304 y prueba `file://` validan el diseño antes de migrar funcionalidad.

---

## Fase 3: Historia 1 — Consultar las diez áreas del dashboard (Prioridad: P1)

**Objetivo**: presentar todo el contenido vigente, navegación, diseño responsive y estados del servidor de forma coherente.

**Prueba independiente**: Playwright recorre Hoy, Resumen, Agenda, Forma, Actividad, Plan, Nutrición, Peso, Artículos y Notas con fixture sintético; contrasta contenido de negocio con la respuesta de prueba backend, prueba tema claro/oscuro y 375 px/tableta/escritorio, sin errores de consola/red ni escrituras inesperadas.

- [ ] T017 [P] [US1] Definir tokens de color, tipografía, espaciado, radios, sombras, estados y gráficos para temas claro/oscuro en `frontend/src/styles/tokens.css` y `frontend/src/styles/theme.css`; verificar contraste y `prefers-reduced-motion` en `frontend/tests/unit/styles/`.
- [ ] T018 [P] [US1] Implementar `PageHeader`, `MetricCard`, `StatusIndicator`, `LoadingSkeleton`, `EmptyState`, `ErrorState`, `OfflineIndicator` y `ConfirmDialog` accesibles en `frontend/src/components/common/` y pruebas RTL correspondientes en `frontend/tests/unit/components/common/`.
- [ ] T019 [US1] Implementar `AppSidebar`, `MobileNavigation`, cabecera con fecha/datos/sync/tema y layout responsive compartido en `frontend/src/components/layout/`; comprobar navegación por teclado, Escape y foco en `frontend/tests/e2e/layout.spec.ts`.
- [ ] T020 [P] [US1] Migrar Hoy y Resumen con entrenamiento del día, recuperación, competición próxima, objetivos/progreso semanal, veredicto, indicadores, avisos, recomendaciones, evolución y cumplimiento en `frontend/src/features/hoy/` y `frontend/src/features/resumen/`; cubrir respuestas vacías y parciales en pruebas unitarias/integración de esas funciones.
- [ ] T021 [P] [US1] Migrar Agenda con calendario, sesiones/actividades, navegación temporal, detalle diario, recuperación y cumplimiento en `frontend/src/features/agenda/`; crear pruebas de fechas y navegación en `frontend/tests/unit/features/agenda/` y `frontend/tests/e2e/agenda.spec.ts`.
- [ ] T022 [P] [US1] Migrar Forma y las métricas de VO2 máx., VFC, estado/carga/equilibrio, predicciones, umbral, recuperación, sueño y material/desgaste en `frontend/src/features/forma/`; usar series entregadas por API y cubrir campos ausentes en `frontend/tests/integration/features/forma/`.
- [ ] T023 [P] [US1] Migrar calendario, semanas, competiciones, objetivos, cumplimiento y detalle de sesiones de Plan en `frontend/src/features/plan/`; demostrar que cliente no calcula ni reescribe sesiones/plan en `frontend/tests/integration/features/plan/`.
- [ ] T024 [P] [US1] Migrar consulta de menús, calendario, calorías/carbohidratos y anotaciones de Nutrición en `frontend/src/features/nutricion/`; usar valores de API sin recomputar objetivos y cubrir fechas/datos incompletos en `frontend/tests/integration/features/nutricion/`.
- [ ] T025 [P] [US1] Migrar consulta de peso, composición corporal, historial, diferencias y series existentes en `frontend/src/features/peso/`; verificar nulos, mediciones incompletas y que diferencias presentadas provienen de backend en `frontend/tests/integration/features/peso/`.
- [ ] T026 [P] [US1] Migrar índice, lectura, navegación y tablas de Artículos como contenido accesible y seguro en `frontend/src/features/articulos/`; probar texto largo, tablas y rechazo de HTML inseguro en `frontend/tests/integration/features/articulos/`.
- [ ] T027 [US1] Integrar las diez rutas, estados de carga/vacío/error y navegación de fechas en `frontend/src/app/router.tsx` y `frontend/src/features/`; cubrir el recorrido completo en `frontend/tests/e2e/dashboard.spec.ts` y contrastar textos/datos con la referencia sintética.
- [ ] T028 [US1] Implementar pruebas visuales sintéticas de diez pestañas, estados y temas en `frontend/tests/visual/` para 375 px, tableta y escritorio; registrar y aprobar solo diferencias intencionadas con evidencia en `specs/0093-modernizacion-frontend/evidencias/visual-us1.md`.

**Punto de control**: diez pestañas y navegación principal tienen paridad verificable; no hay overflow horizontal; ninguna pestaña produce sync involuntaria ni cálculo de negocio local.

---

## Fase 4: Historia 2 — Explorar actividades, métricas y gráficas (Prioridad: P1)

**Objetivo**: conservar búsqueda, filtros, ordenación, detalles, comparativas y todas las visualizaciones deportivas con ECharts.

**Prueba independiente**: buscar/filtrar/ordenar una colección sintética, abrir actividad con series parciales, revisar vueltas/zonas/clima, comparar dos actividades y validar gráficas, tabla alternativa y valores nulos contra sus respuestas de referencia.

- [ ] T029 [P] [US2] Crear componentes ECharts reutilizables `ChartCard`, `TimeSeriesChart`, `CategoryChart` y tabla alternativa accesible en `frontend/src/components/charts/`; aceptar datos y unidades listos desde API, gestionar resize/tema y llamar `dispose()` al desmontar; probar con `frontend/tests/unit/components/charts/`.
- [ ] T030 [US2] Configurar imports selectivos de ECharts y carga diferida de módulos pesados sin romper la salida offline en `frontend/src/components/charts/` y `frontend/vite.config.ts`; medir bundle, render, cambio de vista y memoria y comparar con `specs/0093-modernizacion-frontend/evidencias/rendimiento-inicial.md`.
- [ ] T031 [US2] Migrar listados de actividad, búsqueda, tipo/periodo, ordenación, unidad, paginación/carga adicional y estados en `frontend/src/features/actividad/ActivityListPage.tsx` y `frontend/src/features/actividad/hooks/`; probar filtros y orden con fixtures sintéticos en `frontend/tests/unit/features/actividad/`.
- [ ] T032 [US2] Migrar detalle de actividad, métricas, series de ritmo/FC/cadencia/potencia/elevación, vueltas, intervalos, zonas cardíacas, clima y valores ausentes en `frontend/src/features/actividad/ActivityDetailPage.tsx`; probar series incompletas y 0 vs null en `frontend/tests/integration/features/actividad/`.
- [ ] T033 [US2] Migrar comparación de dos actividades, diferencias y resumen copiable en `frontend/src/features/actividad/ActivityComparison.tsx`; conservar comparación offline según el contrato de presentación, sin duplicar métricas; probar selección/limpieza y equivalencia con referencia en `frontend/tests/e2e/activity-comparison.spec.ts`.
- [ ] T034 [P] [US2] Sustituir gráficas manuales inventariadas de VO2, VFC, carga, volumen, kilometraje planificado/realizado, zonas, FC, ritmo, recuperación/sueño, peso, predicciones, umbral, vueltas/series y comparativas en `frontend/src/features/` por los componentes ECharts; generar cobertura visual en `frontend/tests/visual/charts.spec.ts`.
- [ ] T035 [US2] Validar tooltips, leyendas, zoom/selección útil, unidades, es-ES, temas, valores nulos y tabla textual con Playwright/axe en `frontend/tests/e2e/charts-accessibility.spec.ts`; adjuntar revisión manual de teclado, lector de pantalla y contraste en `specs/0093-modernizacion-frontend/evidencias/accesibilidad-graficas.md`.
- [ ] T036 [US2] Ejecutar pruebas de paridad de actividad y gráficas por fila de `specs/0093-modernizacion-frontend/inventario-funcional.md`; guardar resultados sintéticos, screenshots y rendimiento en `specs/0093-modernizacion-frontend/evidencias/paridad-us2.md`.

**Punto de control**: gráficas y comparativas reflejan datos del backend/snapshot sin cálculo deportivo de frontend; instancia ECharts se libera y el bundle/rendimiento se mantiene dentro del presupuesto aprobado.

---

## Fase 5: Historia 3 — Gestionar anotaciones y operaciones existentes (Prioridad: P1)

**Objetivo**: conservar operaciones de escritura mediante FastAPI, validación, confirmación y recuperación ante errores.

**Prueba independiente**: CRUD sintético de notas y comidas, edición/cancelación y confirmación de borrado; validar error de campo, conflicto, pérdida de conexión y conservación del borrador; verificar consultas/mutaciones y claves de caché sin inspeccionar logs con payload.

- [ ] T037 [P] [US3] Migrar lectura, consulta por fecha, creación, edición, cancelación, validación, reintento y borrado confirmado de Notas en `frontend/src/features/notas/`; integrar React Hook Form/Zod solo donde aporte valor y cubrir 422/409/5xx/offline en `frontend/tests/integration/features/notas/`.
- [ ] T038 [P] [US3] Migrar formulario y agenda de comidas con fecha, momento, borrador, guardar/cancelar/editar/borrar y errores en `frontend/src/features/nutricion/MealForm.tsx` y `frontend/src/features/nutricion/MealCalendar.tsx`; probar validación sin duplicar reglas backend en `frontend/tests/integration/features/nutricion/`.
- [ ] T039 [P] [US3] Migrar operaciones de escritura que la auditoría confirme para peso y mediciones de báscula en `frontend/src/features/peso/`; usar únicamente API v1 y validar rechazo/conflicto con mocks en `frontend/tests/integration/features/peso/`.
- [ ] T040 [US3] Migrar operaciones de edición existentes del Plan únicamente si la UI y el contrato actual las ofrecen, en `frontend/src/features/plan/`; probar confirmación, conflicto y datos persistidos mediante API simulada en `frontend/tests/integration/features/plan/`, sin introducir escrituras Garmin ni nuevas reglas.
- [ ] T041 [US3] Centralizar mutaciones tipadas, invalidación de claves afectadas, reintento selectivo y mensajes accesibles en `frontend/src/api/mutations.ts` y `frontend/src/api/errors.ts`; probar 200, 409, 422, timeout y errores de DB en `frontend/tests/integration/api/mutations.test.ts`.
- [ ] T042 [US3] Probar en Playwright creación/edición/borrado y diálogos de confirmación, errores conservando el borrador y ausencia de texto sensible en console/network logs en `frontend/tests/e2e/notes-meals.spec.ts` y `frontend/tests/e2e/writes-errors.spec.ts`.
- [ ] T043 [US3] Verificar en tests de contrato que las rutas de mutación usan el prefijo `/api/v1/`, cabecera local, errores Pydantic y protección Host/Origin vigente sin ampliar CORS; añadir cobertura en `backend/tests/contract/test_frontend_contract.py` solo si el contrato actual no tiene cobertura equivalente.

**Punto de control**: CRUD y operaciones actuales conservados con errores legibles y sin pérdida de borrador; escrituras pasan solo por API local y quedan bloqueadas en modo snapshot.

---

## Fase 6: Historia 4 — Usar la aplicación en snapshot offline y clientes existentes (Prioridad: P1)

**Objetivo**: abrir dashboard React como HTML local sin servidor/red y conservar Cordova, Android nativo y Connect IQ.

**Prueba independiente**: navegador real abre HTML con snapshot sintético usando `file://` sin backend ni internet; recorre rutas, muestra antigüedad, gráficas, navegación y operaciones bloqueadas, y registra cero solicitudes HTTP externas; Cordova usa los mismos componentes/HTML y las pruebas nativas existentes permanecen válidas.

- [ ] T044 [US4] Implementar proveedor offline que lea configuración y JSON de snapshot embebido con parser tipado, muestre `generated_at` y no cree consultas ni mutaciones API en `frontend/src/offline/`; cubrir snapshots válidos, antiguos, incompletos y no disponibles en `frontend/tests/unit/offline/`.
- [ ] T045 [US4] Implementar empaquetador de HTML autocontenido que inserte JS clásico, CSS y JSON escapado, sin concatenar HTML inseguro ni referencias externas, en `frontend/scripts/` y `frontend/src/offline/`; verificar estructura, escape de `</script>`, CSP compatible y ausencia de CDN en `frontend/tests/integration/offline/`.
- [ ] T046 [US4] Adaptar el pipeline backend de `backend/app/cli/generar_dashboard.py` y `backend/app/services/snapshot_service.py` para que siga generando snapshots y delegue el empaquetado de presentación al build React, conservando el formato requerido por Android/reloj; probar destino temporal con fixtures sintéticos en `backend/tests/integration/test_snapshots.py` y `frontend/tests/integration/offline/`.
- [ ] T047 [US4] Adaptar `frontend/ensamblar.py`, `frontend/serve.py` y `backend/app/cli/servidor_local.py` para servir el build conectado en 5180, conservar `/api/v1/` en 5182 y generar/suministrar el HTML offline sin localhost desde `file://`; cubrir puertos, rutas y cierre de procesos en `frontend/tests/test_ensamblar.py`, `frontend/tests/test_lanzador.py` y pruebas CLI pertinentes.
- [ ] T048 [US4] Migrar launcher `Abrir dashboard.bat`, `Actualizar dashboard.bat` y `run_sync.bat` al flujo de compilación/arranque documentado, manteniendo rutas relativas, detección de puertos y cierre de procesos en sus ficheros actuales; añadir prueba de comportamiento de scripts sin ejecutar sincronización real.
- [ ] T049 [US4] Adaptar empaquetado Apache Cordova para reutilizar HTML React autocontenido y recursos locales en la configuración existente de `android/`/Cordova; probar `file://`/WebView, ruta de snapshot y cero dependencias CDN sin migrar a Capacitor.
- [ ] T050 [US4] Verificar paridad de tarjetas y artefactos de Android nativo Kotlin/Compose comparando `android/paridad.json` con la matriz de funcionalidades; modificar solo referencias rotas y añadir pruebas de snapshot nativo en `android/` y `backend/tests/integration/test_snapshots.py`.
- [ ] T051 [US4] Verificar generación y contratos JSON existentes de Connect IQ/Forerunner 255; mantener cálculos fuera del reloj y demostrar que la retirada web no rompe scripts ni recursos fuente en `connectiq/` y pruebas de `comprobar.py`.
- [ ] T052 [US4] Ejecutar Playwright offline con backend/red bloqueados contra el HTML de `file://`; comprobar todas las rutas, gráficas, fecha/antigüedad, escrituras deshabilitadas, cero peticiones externas y ausencia de errores en `frontend/tests/e2e/offline-file.spec.ts`; guardar captura sintética y log en `specs/0093-modernizacion-frontend/evidencias/offline-us4.md`.
- [ ] T053 [US4] Verificar inicio conectado, Swagger, Host/Origin, `X-Notas`, puerto ocupado, cierre y ausencia de procesos huérfanos con fixtures/control local en `frontend/tests/e2e/launcher-api.spec.ts` y las pruebas existentes del backend.

**Punto de control**: la misma aplicación React funciona conectada y offline, dashboard offline abre desde `file://`, Cordova reutiliza su artefacto y Android/Connect IQ conservan el pipeline probado.

---

## Fase 7: Pulido y controles transversales

**Objetivo**: cerrar criterios de aceptación, endurecer CI, documentar y retirar el frontend legacy solo tras prueba de paridad.

- [ ] T054 [P] Añadir a `.github/workflows/` Node 24, `npm ci`, generación/comprobación OpenAPI, strict, lint, formato, Vitest/RTL, build conectado/offline, Playwright y axe; conservar comprobaciones Python, backend, Android, Connect IQ y política de Git.
- [ ] T055 [P] Añadir controles arquitectónicos a `comprobar.py` para detectar contratos generados desactualizados, importaciones a PostgreSQL/Garmin desde frontend, dependencias circulares/prohibidas, HTML externo/legacy operativo y referencias que impedirían borrar un módulo; crear pruebas en `frontend/tests/architecture/`.
- [ ] T056 [P] Añadir pruebas Playwright de todos los flujos principales, tamaños, temas, datos parciales, backend/DB ausente, validación, conflicto, offline y recuperación; documentar falsos positivos prohibidos y revisar consola/red en `frontend/tests/e2e/`.
- [ ] T057 Documentar auditoría manual WCAG 2.2 AA —teclado, foco, contraste, lector de pantalla, gráficas y móvil— y registrar incidencias/resolución con evidencia en `specs/0093-modernizacion-frontend/evidencias/accesibilidad-final.md`.
- [ ] T058 Medir después de la migración las mismas cinco ejecuciones, navegador, entorno y datos sintéticos que T005; registrar medianas, requests, bytes, memoria, móvil y diferencias en `specs/0093-modernizacion-frontend/evidencias/rendimiento-final.md`; corregir regresiones sobre 10 % o solicitar revisión de spec antes del cierre.
- [ ] T059 Comparar matriz funcional completa con capturas y fixtures, completar trazabilidad FR-001–FR-020 y SC-001–SC-010 en `specs/0093-modernizacion-frontend/matriz-trazabilidad.md`, adjuntar pruebas ejecutadas/omitidas y documentar las diferencias visuales aprobadas en `specs/0093-modernizacion-frontend/evidencias/`.
- [ ] T060 Eliminar solo después de T027–T059 y evidencia aprobada los componentes, estilos, gráficas SVG, rutas y scripts Vanilla sustituidos de `frontend/src/`, `frontend/ensamblar.py` y `ui/`; conservar/migrar en la misma tarea cualquier módulo compartido con apps nativas, generadores o pruebas; verificar búsqueda de referencias y cero rutas legacy.
- [ ] T061 Actualizar `.gitignore`, manifests y artefactos de Cordova si procede para que `node_modules`, capturas/fixtures sensibles y builds no versionados queden excluidos; comprobar que `dashboard.html`, `.env`, `.garmin_tokens` y datos nunca se añaden a Git.
- [ ] T062 Actualizar `README.md`, `ARQUITECTURA.md`, `AGENTS.md`, `CLAUDE.md`, `CHANGELOG.md`, documentación backend afectada, guías frontend/instalación/build/testing/offline, skills pertinentes y diagramas; documentar Node/npm/versiones exactas, paquetes, scripts y límites sin instrucciones obsoletas.

**Punto de control**: todos los criterios con evidencia; pruebas fallidas corregidas y omisiones justificadas; no se ha ocultado ninguna regresión.

---

## Fase 8: Registro y cierre (fija)

**Objetivo**: validar trazabilidad, funcionamiento del producto y cierre documental conforme a `sdd.md`.

- [ ] T063 Ejecutar `comprobar.py coherencia`, `comprobar.py contrato`, `comprobar.py git`, controles del backend/API, Android, Connect IQ, offline, docs y reglas aplicables; registrar cada resultado y estado actual en `specs/0093-modernizacion-frontend/evidencias/validacion-final.md`.
- [ ] T064 Ejecutar `npm ci`, `npm run typecheck`, `npm run lint`, `npm run format:check`, `npm run test`, build conectado/offline, Playwright y axe; incluir número de pruebas, pases, fallos y omisiones justificadas en `specs/0093-modernizacion-frontend/evidencias/validacion-final.md`.
- [ ] T065 Generar salida snapshot únicamente con fixtures sintéticos a un destino temporal mediante el CLI/backend de `backend/app/cli/generar_dashboard.py` o su ruta de prueba equivalente; demostrar que no hubo sincronización, escrituras en Garmin ni reemplazo del dashboard personal en `specs/0093-modernizacion-frontend/evidencias/validacion-final.md`.
- [ ] T066 Revisar en Edge/Chrome conectado y `file://`, escritorio/tableta/375 px, diez pestañas, tema claro/oscuro, capturas y consola/red; añadir resultado y referencias de evidencia en `specs/0093-modernizacion-frontend/evidencias/validacion-final.md`.
- [ ] T067 Actualizar `docs/criterios.md` con una fila por SC-001–SC-010 y FR-001–FR-020 y su prueba/evidencia; actualizar `docs/fuente/historial.json` y regenerar `docs/ingenieria-inversa.html` solo con `docs/generar.py`; ejecutar `comprobar.py specs` y `comprobar.py docs` e informar resultados.
- [ ] T068 Actualizar `specs/README.md` si cambia estado del producto; revisar pendientes P1–P4 en `spec.md`; dejar `**Estado**: cerrada` y entrada de cierre con commit/evidencia solo cuando todos los criterios obligatorios estén verificados.
- [ ] T069 Confirmar `git status`, rama, commits y archivos uno a uno; `git diff --check`; revisar que no se añadieron artefactos sensibles, datos reales o ficheros generados prohibidos en `specs/0093-modernizacion-frontend/evidencias/` y raíz.
- [ ] T070 Preparar informe de cierre con arquitectura, versiones lockfile, capacidades migradas/eliminadas, ficheros, recuento de requisitos/tareas/tests, resultados y omisiones, rendimiento, accesibilidad, seguridad, evidencias, riesgos y deuda en `specs/0093-modernizacion-frontend/informe-final.md`; dejar la rama sin integrar y esperar «pásalo».

**Punto de control de cierre**: no cerrar la spec ni afirmar éxito global con criterios obligatorios pendientes, pruebas rojas o ausencia de evidencia.

## Dependencias y orden

- Preparación: T001–T006. T002, T003, T004 y T005 pueden avanzar en paralelo una vez iniciado el inventario; T006 depende de conocer las referencias del inventario.
- Base: T007–T016, después de la preparación. T009, T010 y T015 pueden realizarse en paralelo a la configuración común; T011–T014 dependen de T007. T016 depende de T012 y T014.
- US1: después de T016; T020–T026 son migraciones separables por carpeta, mientras T019 debe completarse antes de integrar rutas. T027–T028 cierran la historia.
- US2: después de base y con contratos verificados; T029 antecede gráficas; T031–T034 pueden repartirse por ficheros tras definir el componente. T035–T036 cierran paridad y accesibilidad.
- US3: después de T012/T014; T037–T040 pueden abordarse por funcionalidad; T041 es transversal a mutaciones y T042–T043 verifican cierre y contrato.
- US4: T015 debe demostrar que el build es viable antes de T044–T046; T047–T053 dependen del proveedor offline/paquete y se ordenan por consumidores.
- Pulido/cierre: después de las cuatro historias. T054–T059 forman los gates de eliminación; T060 no empieza hasta que toda paridad esté demostrada. T063–T070 solo después de completar retirada y documentación.

## Estrategia de implementación

1. Primero auditoría, referencia sintética y comprobación del empaquetado offline.
2. Construir API, proveedor, caché y shell accesible antes de migrar las vistas; mantener el flujo actual ejecutable durante esta transición en la rama.
3. Migrar historias por bloque funcional con pruebas y comparación de evidencia tras cada bloque. US1 establece el MVP visible; US2 completa detalle/gráficas, US3 escrituras y US4 distribución sin conexión/clientes.
4. No activar ni retirar superficie previa hasta que el equivalente React pase sus criterios independientes.
5. Eliminar legacy al final, revisar consumidores en `ui/` y apps, y cerrar con todas las pruebas/criterios trazables.

## Notas de gobierno

- Comandos y nombres de scripts en esta lista describen el resultado a construir; se confirmarán contra `package.json` durante T007/T008 antes de usarlos.
- T063/T064/T067 distinguen explícitamente pruebas pasadas, fallidas y omitidas. Nada no ejecutado se marcará como superado.
- Cada fase y tarea verificada se commitea en `refactor/0093-modernizacion-frontend`, con `tipo(0093): descripción en español` y `git add` fichero a fichero. Sin push, PR, build/install móvil o merge sin autorización expresa.
- No ejecutar tareas de implementación hasta que el usuario autorice esa fase tras revisar este plan y el análisis.
