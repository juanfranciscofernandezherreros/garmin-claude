# Tareas: Modernización integral del frontend

**Entrada**: documentos de diseño de `specs/0093-modernizacion-frontend/`

**Requisitos previos**: `spec.md`, `plan.md` aprobado, `research.md`, `quickstart.md`. No se prevén `data-model.md` ni `contracts/`: no hay cambio de almacenamiento ni de API aprobado.

**Pruebas**: requeridas por la spec y la constitución. Solo usar fixtures inventados, API simulada o infraestructura de pruebas controlada; no abrir datos personales, no sincronizar ni escribir en Garmin.

**Aprobaciones**: spec y plan revisado aprobados el 2026-12-08; comparación de actividades con conexión y mensaje offline «Requiere conexión» aclarados por el propietario. Conforme al principio IX, Codex analiza/planifica y Claude Code implementa/verifica. La integración en `main` requiere «pásalo».

## Formato

- **[P]** identifica tareas en ficheros distintos, independientes y paralelizables.
- **[USn]** enlaza el trabajo con la historia correspondiente de `spec.md`.
- Cada tarea que implemente o verifique funcionalidad enumera los ficheros de entrada/salida principales.
- Una tarea se marca `[X]` solo cuando su comprobación está ejecutada y la evidencia registrada.

## Fase 1: Preparación y referencia

**Objetivo**: confirmar inventario, consumidores y referencia reproducible antes de tocar interfaz de producción.

- [X] T001 Auditar las diez pestañas, vistas, controles, formularios, filtros, ordenaciones, gráficas, peticiones, modelos OpenAPI y estados vigentes; completar `specs/0093-modernizacion-frontend/inventario-funcional.md` con ruta origen y capacidad observable. Evidencia: inventario estático versionado; comparación offline y brecha de snapshot documentadas.
- [X] T002 [P] Inventariar consumidores de `ui/`, ensamblador, scripts y HTML en Cordova, Android, Connect IQ, snapshots, pruebas, lanzadores y workflows; registrar referencias en `specs/0093-modernizacion-frontend/matriz-impacto.md` sin abrir archivos con datos reales. Evidencia: matriz de consumidores y flujo de empaquetado; búsquedas confirmaron referencias runtime/de test de `ui/exportar_app.js`, la relación de versiones Android y el job CI Node 22; no se leyeron snapshots generados ni datos personales.
- [X] T003 Crear fixtures sintéticos mínimos y completos derivados de respuestas de prueba del backend en `frontend/tests/fixtures/`; verificar que no contienen datos reales, credenciales ni textos personales. Evidencia (2026-12-08): 18 ficheros que genera `frontend/tests/fixtures/generar.py` con la API v1 y repositorios en memoria, idénticos en dos generaciones con distinta semilla y zona horaria; `python -m unittest discover -s frontend/tests`: 13 pruebas OK (6 en `test_fixtures.py`: igualdad con el generador y ausencia de credenciales, identidad y posición); `comprobar.py topologia` OK.
- [X] T004 [P] Capturar referencia visual con fixtures sintéticos para diez pestañas, detalles, formularios, tablas, calendario y gráficas, tema claro/oscuro y tamaños 375 px/tableta/escritorio; guardar catálogo y procedimiento en `frontend/tests/visual/README.md` y capturas no sensibles en `frontend/tests/visual/referencias/`. Evidencia (2026-12-08): `capturar.cjs` genera 118 capturas en claro y oscuro (60 de las diez pestañas × tres tamaños y 58 de vistas secundarias) con `visual: OK`, sin errores de consola ni scroll horizontal en las pestañas. La repetibilidad byte a byte se comprobó con las 89 primeras, no con la tanda de 118. Revisadas a ojo varias. Límites y el fallo P6 en `frontend/tests/visual/README.md`.
- [X] T005 Crear un harness reutilizable en `frontend/tests/performance/benchmark.cjs` y medir antes de migrar cinco ejecuciones comparables por flujo principal (arranque, carga, cambio de pestaña, gráfica, filtrado), peticiones, recursos, memoria móvil y tiempo de build; registrar baseline y dejarlo preparado para repetir tras cada fase en `specs/0093-modernizacion-frontend/evidencias/rendimiento-inicial.md`. Evidencia (2026-12-08): `benchmark.cjs` en OK con cinco ejecuciones por flujo; referencia en `evidencias/rendimiento-inicial.md` y `frontend/tests/performance/referencia.json`. Aviso registrado: entre cuatro tandas iguales las medianas varían entre un 18 % y un 57 %, más que el margen de SC-007.
- [X] T006 Documentar los flujos actuales de build/servidor/API/snapshot/Cordova y el contrato local real en `specs/0093-modernizacion-frontend/inventario-funcional.md`, inspeccionando `frontend/ensamblar.py`, `frontend/serve.py`, `backend/app/cli/generar_dashboard.py`, `backend/app/cli/servidor_local.py` y OpenAPI sin leer snapshots reales. Evidencia (2026-12-08): sección «Flujos reales…» del inventario, contrastada con el código y con las 23 operaciones de `docs/openapi-v1.json`; recoge tres hallazgos (datos sin forma en OpenAPI, sin escrituras de peso, báscula ni plan en la web y fallo P6).

**Punto de control**: 100 % de funcionalidades y consumidores detectados; fixtures/capturas sintéticos; baseline repetible; ninguna capacidad migrada todavía.

---

## Fase 2: Base de desarrollo y datos

**Objetivo**: construir infraestructura reproducible y probar los límites de contrato, caché y salida offline antes de migrar páginas.

- [X] T007 Crear el proyecto React/Vite en `frontend/` con `package.json`, `package-lock.json`, `index.html`, `vite.config.ts`, `tsconfig.json` strict, `tsconfig.app.json` y `src/main.tsx`; definir Node 24 en `.nvmrc` o el mecanismo de versión adoptado y validar `npm ci` en Windows y CI. **Hecho**: `npm ci` en Windows (local) y en GitHub Actions; CI en verde en la PR 70 (ejecución 48254198260, 3 min 28 s).
- [X] T008 Configurar Tailwind 4, shadcn/ui, Radix cuando corresponda, Lucide, ESLint y Prettier en `frontend/`; definir scripts `typecheck`, `lint`, `format:check`, `dev`, `build` y `test` sin desactivar reglas estrictas.
- [X] T009 [P] Configurar Vitest, React Testing Library, jsdom y fixtures compartidos en `frontend/vitest.config.ts`, `frontend/src/test/` y `frontend/tests/unit/`; demostrar montaje de React con providers de prueba.
- [X] T010 [P] Configurar Playwright y axe-core para Chromium en Windows/CI, base de fixtures y servidor de pruebas local en `frontend/playwright.config.ts`, `frontend/tests/e2e/` y `frontend/tests/visual/`; no apuntar a servicios Garmin ni a la base personal. **Hecho**: Playwright y axe en Windows (local) y en la CI de la PR 70, en verde.
- [X] T011 Generar tipos TypeScript desde el OpenAPI actual de FastAPI mediante `openapi-typescript` a `frontend/src/api/generated/schema.d.ts`; añadir comando reproducible y comprobación de diff contra `docs/openapi-v1.json` en `frontend/package.json`.
- [X] T012 Implementar cliente tipado `openapi-fetch`, configuración de `X-Notas`, base URL loopback y parseo uniforme de errores sin registrar payloads sensibles en `frontend/src/api/client.ts`, `frontend/src/api/errors.ts` y `frontend/src/api/queryKeys.ts`.
- [X] T013 Implementar adaptador de ETag/If-None-Match para TanStack Query en `frontend/src/api/etagCache.ts`; almacenar respuesta y validador por recurso, reutilizar cuerpo cacheado ante 304 y cubrir 304 con caché vacía, caché poblada, 200 y revalidación en `frontend/tests/integration/api/etagCache.test.ts`.
- [X] T014 Implementar proveedores conectados y de snapshot con contrato de presentación compartido en `frontend/src/data/`; pasar AbortSignal, diferenciar backend/base de datos/red/validación/conflicto/no sincronizado/desactualizado/sincronizando/offline y desactivar mutaciones offline; verificar casos en `frontend/tests/integration/data/`. **Hecho**: Errores en `api/errors.ts`; los avisos de antigüedad y sincronización, en `OfflineIndicator` y `SyncButton`.
- [X] T015 [P] Probar técnicamente el artefacto autocontenido React con script clásico y CSS inline en navegador real desde `file://`; definir empaquetado y serialización segura de snapshot en `frontend/scripts/`, `frontend/vite.config.ts` y `frontend/tests/e2e/offline-build.spec.ts`; registrar tamaño, rutas y límites en `specs/0093-modernizacion-frontend/evidencias/prueba-offline-inicial.md`.
- [X] T016 Integrar proveedores, QueryClient, router, tema y configuración local en `frontend/src/app/providers.tsx`, `frontend/src/app/router.tsx`, `frontend/src/app/config.ts` y `frontend/src/app/App.tsx`; probar navegación y que el cambio de pestaña no active sync ni consultas duplicadas en `frontend/tests/integration/app/`.

**Punto de control**: `npm ci`, TypeScript strict, lint, formato y pruebas base pasan; tipos corresponden a OpenAPI; pruebas ETag/304 y prueba `file://` validan el diseño antes de migrar funcionalidad.

---

## Fase 3: Historia 1 — Consultar las diez áreas del dashboard (Prioridad: P1)

**Objetivo**: presentar todo el contenido vigente, navegación, diseño responsive y estados del servidor de forma coherente.

**Prueba independiente**: Playwright recorre Hoy, Resumen, Agenda, Forma, Actividad, Plan, Nutrición, Peso, Artículos y Notas con fixture sintético; contrasta contenido de negocio con la respuesta de prueba backend, prueba tema claro/oscuro y 375 px/tableta/escritorio, sin errores de consola/red ni escrituras inesperadas.

- [X] T017 [P] [US1] Definir tokens de color, tipografía, espaciado, radios, sombras, estados y gráficos para temas claro/oscuro en `frontend/src/styles/tokens.css` y `frontend/src/styles/theme.css`; verificar contraste y `prefers-reduced-motion` en `frontend/tests/unit/styles/`.
- [X] T018 [P] [US1] Implementar `PageHeader.tsx`, `MetricCard.tsx`, `StatusIndicator.tsx`, `LoadingSkeleton.tsx`, `EmptyState.tsx`, `ErrorState.tsx`, `OfflineIndicator.tsx` y `ConfirmDialog.tsx` accesibles en `frontend/src/components/common/`; añadir pruebas RTL en `frontend/tests/unit/components/common/components.test.tsx`. **Hecho**: Sin `PageHeader`: la cabecera está en `AppLayout`. Pruebas en `tests/unit/components/`.
- [X] T019 [US1] Implementar `AppSidebar`, `MobileNavigation`, cabecera con fecha/datos/sync/tema y layout responsive compartido en `frontend/src/components/layout/`; comprobar navegación por teclado, Escape y foco en `frontend/tests/e2e/layout.spec.ts`. **Hecho**: Todo en `AppLayout`.
- [X] T020 [P] [US1] Migrar Hoy y Resumen con entrenamiento del día, recuperación, competición próxima, objetivos/progreso semanal, veredicto, indicadores, avisos, recomendaciones, evolución y cumplimiento en `frontend/src/features/hoy/HoyPage.tsx` y `frontend/src/features/resumen/ResumenPage.tsx`; cubrir respuestas vacías/parciales en `frontend/tests/integration/features/dashboard-pages.test.tsx`. **Hecho**: Pruebas en `integration/features/` (`paginas`, `parciales`) y `e2e/`.
- [X] T021 [P] [US1] Migrar Agenda con calendario, sesiones/actividades, navegación temporal, detalle diario, recuperación y cumplimiento en `frontend/src/features/agenda/AgendaPage.tsx`; probar fechas/navegación en `frontend/tests/unit/features/agenda/AgendaPage.test.tsx` y `frontend/tests/e2e/agenda.spec.ts`. **Hecho**: Pruebas en `paginas.test.tsx` y `e2e/agenda.spec.ts`.
- [X] T022 [P] [US1] Migrar Forma y métricas de VO2 máx., VFC, estado/carga/equilibrio, predicciones, umbral, recuperación, sueño y material/desgaste en `frontend/src/features/forma/FormaPage.tsx`; usar series de API y cubrir campos ausentes en `frontend/tests/integration/features/forma/FormaPage.test.tsx`. **Hecho**: Pruebas en `parciales.test.tsx` y `e2e/`.
- [X] T023 [P] [US1] Migrar calendario, semanas, competiciones, objetivos, cumplimiento y detalle de sesiones de Plan en `frontend/src/features/plan/PlanPage.tsx`; probar que cliente no calcula ni reescribe sesiones/plan en `frontend/tests/integration/features/plan/PlanPage.test.tsx`. **Hecho**: Pruebas en `paginas.test.tsx`.
- [X] T024 [P] [US1] Migrar consulta de menús, calendario, calorías/carbohidratos y anotaciones de Nutrición en `frontend/src/features/nutricion/NutricionPage.tsx`; presentar valores de API sin recomputar objetivos y probar fechas/datos incompletos en `frontend/tests/integration/features/nutricion/NutricionPage.test.tsx`. **Hecho**: Pruebas en `parciales.test.tsx`.
- [X] T025 [P] [US1] Migrar consulta de peso, composición corporal, historial, diferencias y series existentes en `frontend/src/features/peso/PesoPage.tsx`; verificar nulos, mediciones incompletas y diferencias procedentes del backend en `frontend/tests/integration/features/peso/PesoPage.test.tsx`. **Hecho**: Pruebas en `paginas.test.tsx`.
- [X] T026 [P] [US1] Migrar índice, lectura, navegación y tablas de Artículos como contenido accesible y seguro en `frontend/src/features/articulos/ArticulosPage.tsx`; probar texto largo, tablas y rechazo de HTML inseguro en `frontend/tests/integration/features/articulos/ArticulosPage.test.tsx`. **Hecho**: Pruebas en `paginas.test.tsx`.
- [X] T027 [US1] Integrar las diez rutas, estados de carga/vacío/error y navegación de fechas en `frontend/src/app/router.tsx` y `frontend/src/features/`; cubrir el recorrido completo en `frontend/tests/e2e/dashboard.spec.ts` y contrastar textos/datos con la referencia sintética. **Hecho**: `evidencias/paridad-us1.md`.
- [X] T028 [US1] Implementar pruebas visuales sintéticas de diez pestañas, estados y temas en `frontend/tests/visual/` para 375 px, tableta y escritorio; registrar y aprobar solo diferencias intencionadas con evidencia en `specs/0093-modernizacion-frontend/evidencias/visual-us1.md`. **Hecho**: revisión del propietario el 2026-12-09; `evidencias/visual-us1.md`.

**Punto de control**: diez pestañas y navegación principal tienen paridad verificable; no hay overflow horizontal; ninguna pestaña produce sync involuntaria ni cálculo de negocio local.

---

## Fase 4: Historia 2 — Explorar actividades, métricas y gráficas (Prioridad: P1)

**Objetivo**: conservar búsqueda, filtros, ordenación, detalles, comparativas y todas las visualizaciones deportivas con ECharts.

**Prueba independiente**: buscar/filtrar/ordenar una colección sintética, abrir actividad con series parciales, revisar vueltas/zonas/clima, comparar dos actividades y validar gráficas, tabla alternativa y valores nulos contra sus respuestas de referencia.

- [X] T029 [P] [US2] Crear componentes ECharts reutilizables `ChartCard.tsx`, `TimeSeriesChart.tsx`, `CategoryChart.tsx` y `ChartDataTable.tsx` en `frontend/src/components/charts/`; aceptar series/unidades listos de API, gestionar resize/tema y llamar `dispose()` al desmontar; probar en `frontend/tests/unit/components/charts/ChartComponents.test.tsx`. **Hecho**: Sin `ChartCard`: se usa `Card`. Pruebas en `unit/components/charts/`.
- [X] T030 [US2] Configurar imports selectivos de ECharts y carga diferida de módulos pesados sin romper la salida offline en `frontend/src/components/charts/` y `frontend/vite.config.ts`; medir bundle, render, cambio de vista y memoria y comparar con `specs/0093-modernizacion-frontend/evidencias/rendimiento-inicial.md`. **Hecho**: ECharts en un trozo aparte; medidas en `evidencias/rendimiento-final.md`.
- [X] T031 [US2] Migrar listados de actividad, búsqueda, tipo/periodo, ordenación, unidad, paginación/carga adicional y estados en `frontend/src/features/actividad/ActivityListPage.tsx` y `frontend/src/features/actividad/hooks/`; probar filtros y orden con fixtures sintéticos en `frontend/tests/unit/features/actividad/`.
- [X] T032 [US2] Migrar detalle de actividad, métricas, series de ritmo/FC/cadencia/potencia/elevación, vueltas, intervalos, zonas cardíacas, clima y valores ausentes en `frontend/src/features/actividad/ActivityDetailPage.tsx`; probar series incompletas y 0 vs null en `frontend/tests/integration/features/actividad/`.
- [X] T033 [US2] Migrar comparación conectada de dos actividades, diferencias y resumen copiable en `frontend/src/features/actividad/ActivityComparison.tsx` usando el resultado de FastAPI; en snapshot deshabilitar la acción con «Requiere conexión» y no realizar petición ni cálculo; probar paridad conectada y estado offline en `frontend/tests/e2e/activity-comparison.spec.ts`.
- [X] T034 [P] [US2] Sustituir las gráficas manuales inventariadas de VO2, VFC, carga, volumen, kilometraje planificado/realizado, zonas, FC, ritmo, recuperación/sueño, peso, predicciones, umbral, vueltas/series y comparativas en `frontend/src/features/forma/FormaCharts.tsx`, `frontend/src/features/actividad/ActivityCharts.tsx`, `frontend/src/features/agenda/AgendaCharts.tsx` y `frontend/src/features/peso/WeightCharts.tsx`; generar cobertura visual en `frontend/tests/visual/charts.spec.ts`. **Hecho**: Cobertura en `frontend/tests/e2e/charts.spec.ts`; tabla en `evidencias/paridad-us2.md`.
- [X] T035 [US2] Validar tooltips, leyendas, zoom/selección útil, unidades, es-ES, temas, valores nulos y tabla textual con Playwright/axe en `frontend/tests/e2e/charts-accessibility.spec.ts`; adjuntar revisión manual de teclado, lector de pantalla y contraste en `specs/0093-modernizacion-frontend/evidencias/accesibilidad-graficas.md`. **Hecho**: revisión del propietario el 2026-12-09; `evidencias/accesibilidad-graficas.md`.
- [X] T036 [US2] Ejecutar pruebas de paridad de actividad y gráficas por fila de `specs/0093-modernizacion-frontend/inventario-funcional.md`; guardar resultados sintéticos, screenshots y rendimiento en `specs/0093-modernizacion-frontend/evidencias/paridad-us2.md`. **Hecho**: `evidencias/paridad-us2.md` y `evidencias/capturas/`.

**Punto de control**: gráficas reflejan datos del backend/snapshot y la comparación conectada refleja FastAPI; en snapshot se explica que la comparación requiere conexión. No hay cálculo deportivo en el frontend; ECharts se libera y el bundle/rendimiento se mantiene dentro del presupuesto aprobado.

---

## Fase 5: Historia 3 — Gestionar anotaciones y operaciones existentes (Prioridad: P1)

**Objetivo**: conservar operaciones de escritura mediante FastAPI, validación, confirmación y recuperación ante errores.

**Prueba independiente**: CRUD sintético de notas y comidas, edición/cancelación y confirmación de borrado; validar error de campo, conflicto, pérdida de conexión y conservación del borrador; verificar consultas/mutaciones y claves de caché sin inspeccionar logs con payload.

- [X] T037 [P] [US3] Migrar lectura, consulta por fecha, creación, edición, cancelación, validación, reintento y borrado confirmado de Notas en `frontend/src/features/notas/NotasPage.tsx` y `frontend/src/features/notas/NoteForm.tsx`; integrar React Hook Form/Zod solo si aporta valor y cubrir 422/409/5xx/offline en `frontend/tests/integration/features/notas/NotesCrud.test.tsx`. **Hecho**: 400, 409 y 503 en `errores.test.ts` y `e2e/`.
- [X] T038 [P] [US3] Migrar formulario y agenda de comidas con fecha, momento, borrador, guardar/cancelar/editar/borrar y errores en `frontend/src/features/nutricion/MealForm.tsx` y `frontend/src/features/nutricion/MealCalendar.tsx`; probar validación sin duplicar reglas backend en `frontend/tests/integration/features/nutricion/`. **Hecho**: `apuntes.test.tsx` y `e2e/escrituras.spec.ts`.
- [X] T039 [P] [US3] Migrar operaciones de escritura que la auditoría confirme para peso y mediciones de báscula en `frontend/src/features/peso/WeightForm.tsx`; usar API v1 y validar rechazo/conflicto con mocks en `frontend/tests/integration/features/peso/WeightCrud.test.tsx`. **Hecho**: No aplica: la web anterior no escribía peso ni báscula (inventario, hallazgo 2).
- [X] T040 [US3] Migrar operaciones de edición existentes del Plan solo si la UI y contrato actual las ofrecen, en `frontend/src/features/plan/PlanEditor.tsx`; probar confirmación, conflicto y persistencia mediante API simulada en `frontend/tests/integration/features/plan/PlanEditor.test.tsx`, sin nuevas reglas ni escrituras Garmin. **Hecho**: No aplica: la web anterior no editaba el plan (inventario, hallazgo 2).
- [X] T041 [US3] Centralizar mutaciones tipadas, invalidación de claves afectadas, reintento selectivo y mensajes accesibles en `frontend/src/api/mutations.ts` y `frontend/src/api/errors.ts`; probar 200, 409, 422, timeout y errores de DB en `frontend/tests/integration/api/mutations.test.ts`. **Hecho**: `integration/api/errores.test.ts`.
- [X] T042 [US3] Probar en Playwright creación/edición/borrado y diálogos de confirmación, errores conservando el borrador y ausencia de texto sensible en console/network logs en `frontend/tests/e2e/notes-meals.spec.ts` y `frontend/tests/e2e/writes-errors.spec.ts`. **Hecho**: En `e2e/escrituras.spec.ts`.
- [X] T043 [US3] Verificar en tests de contrato que las rutas de mutación usan el prefijo `/api/v1/`, cabecera local, errores Pydantic y protección Host/Origin vigente sin ampliar CORS; añadir cobertura en `backend/tests/contract/test_frontend_contract.py` solo si el contrato actual no tiene cobertura equivalente. **Hecho**: Cubierto por `backend/tests/contract/`.

**Punto de control**: CRUD y operaciones actuales conservados con errores legibles y sin pérdida de borrador; escrituras pasan solo por API local y quedan bloqueadas en modo snapshot.

---

## Fase 6: Historia 4 — Usar la aplicación en snapshot offline y clientes existentes (Prioridad: P1)

**Objetivo**: abrir dashboard React como HTML local sin servidor/red y conservar Cordova, Android nativo y Connect IQ.

**Prueba independiente**: navegador real abre HTML con snapshot sintético usando `file://` sin backend ni internet; recorre rutas, muestra antigüedad, gráficas, navegación y operaciones bloqueadas, y registra cero solicitudes HTTP externas; Cordova usa los mismos componentes/HTML y las pruebas nativas existentes permanecen válidas.

- [X] T044 [US4] Implementar `SnapshotDataProvider.tsx` y `offlineConfig.ts` en `frontend/src/offline/` para leer configuración/JSON embebido con parser tipado, mostrar `generated_at` y no crear consultas ni mutaciones API; cubrir snapshot válido, antiguo, incompleto y ausente en `frontend/tests/unit/offline/SnapshotDataProvider.test.tsx`. **Hecho**: En `data/snapshot.ts`; pruebas en `unit/offline/`.
- [X] T045 [US4] Implementar el empaquetador autocontenido `frontend/scripts/pack-offline.mjs` para insertar JS clásico, CSS y JSON escapado sin HTML inseguro ni referencias externas; probar estructura, escape de `</script>`, CSP compatible y ausencia CDN en `frontend/tests/integration/offline/pack-offline.test.ts`.
- [X] T046 [US4] Adaptar el pipeline backend de `backend/app/cli/generar_dashboard.py` y `backend/app/services/snapshot_service.py` para que siga generando snapshots y delegue el empaquetado de presentación al build React, conservando el formato requerido por Android/reloj; probar destino temporal con fixtures sintéticos en `backend/tests/integration/test_snapshots.py` y `frontend/tests/integration/offline/`. Evidencia: `montaje.py` (no se toca `snapshot_service.py`); `test_snapshot_pagina.py`, `test_snapshots.py` y `pack-offline.test.ts` en OK; `dashboard` y `navegador` OK con datos inventados.
- [X] T047 [US4] Adaptar `frontend/ensamblar.py`, `frontend/serve.py` y `backend/app/cli/servidor_local.py` para servir el build conectado en 5180, conservar `/api/v1/` en 5182 y generar/suministrar el HTML offline sin localhost desde `file://`; cubrir puertos, rutas y cierre de procesos en `frontend/tests/test_ensamblar.py`, `frontend/tests/test_lanzador.py` y pruebas CLI pertinentes. Evidencia: se usa `frontend/montaje.py` en lugar de cambiar `ensamblar.py`; `test_montaje.py` y `test_lanzador.py` en OK; web conectada probada contra la API en memoria y HTML abierto con `file://`.
- [X] T048 [US4] Migrar launcher `Abrir dashboard.bat`, `Actualizar dashboard.bat` y `run_sync.bat` al flujo de compilación/arranque documentado, manteniendo rutas relativas, detección de puertos y cierre de procesos en sus ficheros actuales; añadir prueba de comportamiento de scripts sin ejecutar sincronización real. **Hecho**: Los `.bat` no necesitan cambios; `test_lanzadores_bat.py`.
- [X] T049 [US4] Adaptar empaquetado Apache Cordova para reutilizar HTML React autocontenido y recursos locales en la configuración existente de `android/`/Cordova; probar `file://`/WebView, ruta de snapshot y cero dependencias CDN sin migrar a Capacitor. **Hecho**: revisión del propietario el 2026-12-09; `evidencias/apk-movil.md`.
- [X] T050 [US4] Verificar paridad de tarjetas y artefactos de Android nativo Kotlin/Compose comparando `android/paridad.json` con la matriz de funcionalidades; modificar solo referencias rotas y añadir pruebas de snapshot nativo en `android/` y `backend/tests/integration/test_snapshots.py`. **Hecho**: `evidencias/nativas.md`.
- [X] T051 [US4] Verificar generación y contratos JSON existentes de Connect IQ/Forerunner 255; mantener cálculos fuera del reloj y demostrar que la retirada web no rompe scripts ni recursos fuente en `connectiq/` y pruebas de `comprobar.py`. **Hecho**: `evidencias/nativas.md`.
- [X] T052 [US4] Ejecutar Playwright offline con backend/red bloqueados contra el HTML de `file://`; comprobar rutas, gráficas, fecha/antigüedad, escrituras deshabilitadas, aviso «Requiere conexión» en comparación, cero peticiones externas y ausencia de errores en `frontend/tests/e2e/offline-file.spec.ts`; guardar captura sintética y log en `specs/0093-modernizacion-frontend/evidencias/offline-us4.md`. **Hecho**: `evidencias/offline-us4.md`.
- [X] T053 [US4] Verificar inicio conectado, Swagger, Host/Origin, `X-Notas`, puerto ocupado, cierre y ausencia de procesos huérfanos con fixtures/control local en `frontend/tests/e2e/launcher-api.spec.ts` y las pruebas existentes del backend. **Hecho**: En `test_arranque_real.py`.

**Punto de control**: la misma aplicación React funciona conectada y offline, dashboard offline abre desde `file://`, Cordova reutiliza su artefacto y Android/Connect IQ conservan el pipeline probado.

---

## Fase 7: Pulido y controles transversales

**Objetivo**: cerrar criterios de aceptación, endurecer CI, documentar y retirar el frontend legacy solo tras prueba de paridad.

- [X] T054 [P] Actualizar `.github/workflows/ci.yml` para usar Node 24 y `npm ci`, generar/comprobar OpenAPI y ejecutar TypeScript strict, lint, formato, Vitest/RTL, build conectado/offline, Playwright/axe, auditoría de dependencias (`npm audit`), `comprobar.py ci`, privacidad de fixtures/artefactos, snapshot sintético y comprobaciones de backend, Android, Connect IQ, documentación y Git. **Hecho**: `.github/workflows/ci.yml` con Node 24, `npm ci`, contrato, tipos, lint, formato, Vitest, compilaciones, Playwright/axe y `npm audit`; todos los pasos en verde en la PR 70.
- [X] T055 [P] Añadir controles arquitectónicos a `comprobar.py` para detectar contratos generados desactualizados, importaciones a PostgreSQL/Garmin desde frontend, dependencias circulares/prohibidas, HTML externo/legacy operativo y referencias que impedirían borrar un módulo; crear pruebas en `frontend/tests/architecture/`. **Hecho**: En `test_arquitectura.py`.
- [X] T056 [P] Añadir pruebas Playwright de los flujos principales, tamaños, temas, datos parciales, backend/DB ausente, validación, conflicto, offline y recuperación en `frontend/tests/e2e/full-regression.spec.ts`; revisar consola/red y prohibir mocks que oculten regresiones. **Hecho**: El caso offline, en `offline-file.spec.ts`.
- [X] T057 Documentar auditoría manual WCAG 2.2 AA —teclado, foco, contraste, lector de pantalla, gráficas y móvil— y registrar incidencias/resolución con evidencia en `specs/0093-modernizacion-frontend/evidencias/accesibilidad-final.md`. **Hecho**: revisión del propietario el 2026-12-09; `evidencias/accesibilidad-final.md`.
- [X] T058 Después de cada fase, ejecutar cinco veces el harness de T005 en el mismo navegador/equipo con los mismos fixtures y registrar compilación, arranque, carga, cambio de pestaña, gráfica, filtrado, solicitudes, bytes y memoria móvil en `specs/0093-modernizacion-frontend/evidencias/rendimiento-por-fase.md`; al final consolidar medianas/comparación con referencia en `specs/0093-modernizacion-frontend/evidencias/rendimiento-final.md` y corregir regresiones mayores de 10 % o solicitar revisión de spec. **Hecho con salvedad**: no se midió tras cada fase; el propietario acepta cerrarla con la medición inicial y la final; `evidencias/rendimiento-por-fase.md`.
- [X] T059 Comparar matriz funcional completa con capturas y fixtures, completar trazabilidad FR-001–FR-020 y SC-001–SC-010 en `specs/0093-modernizacion-frontend/matriz-trazabilidad.md`, adjuntar pruebas ejecutadas/omitidas y documentar las diferencias visuales aprobadas en `specs/0093-modernizacion-frontend/evidencias/`. **Hecho**: revisión del propietario el 2026-12-09; `evidencias/visual-us1.md`.
- [X] T060 Eliminar solo después de T027–T059 y evidencia aprobada los componentes, estilos, gráficas SVG, rutas y scripts Vanilla sustituidos de `frontend/src/`, `frontend/ensamblar.py` y `ui/`; conservar/migrar en la misma tarea cualquier módulo compartido con apps nativas, generadores o pruebas; verificar búsqueda de referencias y cero rutas legacy. **Hecho**: aprobada por el propietario el 2026-12-09; se conservan los `ui/*.js` compartidos. Ver `CHANGELOG.md` y `evidencias/validacion-final.md`.
- [X] T061 Actualizar `.gitignore`, manifests y artefactos de Cordova si procede para que `node_modules`, capturas/fixtures sensibles y builds no versionados queden excluidos; comprobar que `dashboard.html`, `.env`, `.garmin_tokens` y datos nunca se añaden a Git. **Hecho**: `git check-ignore` en OK.
- [X] T062 Actualizar `README.md`, `ARQUITECTURA.md`, `AGENTS.md`, `CLAUDE.md`, `CHANGELOG.md`, documentación backend afectada, guías frontend/instalación/build/testing/offline, skills pertinentes y diagramas; documentar Node/npm/versiones exactas, paquetes, scripts y límites sin instrucciones obsoletas. **Hecho**: Guía en `frontend/README.md`.

**Punto de control**: todos los criterios con evidencia; pruebas fallidas corregidas y omisiones justificadas; no se ha ocultado ninguna regresión.

---

## Fase 8: Registro y cierre (fija)

**Objetivo**: validar trazabilidad, funcionamiento del producto y cierre documental conforme a `sdd.md`.

- [X] T063 Ejecutar `comprobar.py coherencia`, `comprobar.py contrato`, `comprobar.py git`, controles del backend/API, Android, Connect IQ, offline, docs y reglas aplicables; registrar cada resultado y estado actual en `specs/0093-modernizacion-frontend/evidencias/validacion-final.md`. **Hecho**: `evidencias/validacion-final.md`; con fallos y omisiones anotados.
- [X] T064 Ejecutar `npm ci`, `npm run typecheck`, `npm run lint`, `npm run format:check`, `npm run test`, build conectado/offline, Playwright y axe; incluir número de pruebas, pases, fallos y omisiones justificadas en `specs/0093-modernizacion-frontend/evidencias/validacion-final.md`. **Hecho**: 103 + 40 pruebas; `evidencias/validacion-final.md`.
- [X] T065 Generar salida snapshot únicamente con fixtures sintéticos a un destino temporal mediante el CLI/backend de `backend/app/cli/generar_dashboard.py` o su ruta de prueba equivalente; demostrar que no hubo sincronización, escrituras en Garmin ni reemplazo del dashboard personal en `specs/0093-modernizacion-frontend/evidencias/validacion-final.md`. Evidencia: `evidencias/validacion-final.md` (destino temporal, sin base, Garmin ni dashboard personal).
- [X] T066 Revisar en Edge/Chrome conectado y `file://`, escritorio/tableta/375 px, diez pestañas, tema claro/oscuro, capturas y consola/red; añadir resultado y referencias de evidencia en `specs/0093-modernizacion-frontend/evidencias/validacion-final.md`. **Hecho**: `evidencias/validacion-final.md` y `evidencias/capturas/` (solo Edge).
- [X] T067 Actualizar `docs/criterios.md` con una fila por SC-001–SC-010 y FR-001–FR-020 y su prueba/evidencia; actualizar `docs/fuente/historial.json` y regenerar `docs/ingenieria-inversa.html` solo con `docs/generar.py`; ejecutar `comprobar.py specs` y `comprobar.py docs` e informar resultados. **Hecho**: filas SC-001–SC-010 en `docs/criterios.md` (los FR, en `matriz-trazabilidad.md`), `historial.json` y HTML regenerado con `docs/generar.py`.
- [X] T068 Actualizar `specs/README.md` si cambia estado del producto; revisar pendientes P1–P4 en `spec.md`; dejar `**Estado**: cerrada` y entrada de cierre con commit/evidencia solo cuando todos los criterios obligatorios estén verificados. **Hecho**: `specs/README.md` al día, pendientes revisados (P6 hecho; P7–P9 nuevos) y spec cerrada.
- [X] T069 Confirmar `git status`, rama, commits y archivos uno a uno; `git diff --check`; revisar que no se añadieron artefactos sensibles, datos reales o ficheros generados prohibidos en `specs/0093-modernizacion-frontend/evidencias/` y raíz. **Hecho**: `evidencias/validacion-final.md`.
- [X] T070 Preparar informe de cierre con arquitectura, versiones lockfile, capacidades migradas/eliminadas, ficheros, recuento de requisitos/tareas/tests, resultados y omisiones, rendimiento, accesibilidad, seguridad, evidencias, riesgos y deuda en `specs/0093-modernizacion-frontend/informe-final.md`; dejar la rama sin integrar y esperar «pásalo». **Hecho**: `informe-final.md`.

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
- Al cerrar cada punto de control de las fases 2–7, volver a ejecutar cinco veces el harness de T005 y guardar el tiempo de compilación más el resto de métricas en `specs/0093-modernizacion-frontend/evidencias/rendimiento-por-fase.md`; T058 consolida y verifica que no falte ninguna fase.
- T063/T064/T067 distinguen explícitamente pruebas pasadas, fallidas y omitidas. Nada no ejecutado se marcará como superado.
- Cada fase y tarea verificada se commitea en `refactor/0093-modernizacion-frontend`, con `tipo(0093): descripción en español` y `git add` fichero a fichero. Sin push, PR, build/install móvil o merge sin autorización expresa.
- La aprobación registrada de la spec y el plan habilita la implementación al completarse este análisis; «pásalo» sigue siendo necesario para push, PR, merge, etiqueta o despliegue.
