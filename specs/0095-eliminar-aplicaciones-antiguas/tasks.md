---
description: "Tareas de la spec 0095"
---

# Tareas: Retirada definitiva de aplicaciones antiguas

**Entrada**: `spec.md`, `plan.md`, `research.md`, `quickstart.md`, `inventario-candidatos.txt` y `matriz-trazabilidad.md` de esta carpeta.

**Requisitos previos**: spec aprobada (registrada); aprobaciÃ³n del plan requerida antes de iniciar cualquier tarea de implementaciÃ³n.

**Pruebas**: fixtures sintÃ©ticos exclusivamente; comandos y escenarios detallados en `quickstart.md`. No se accede a Garmin real ni a PostgreSQL real.

**OrganizaciÃ³n**: por historia de usuario, con una fase fundacional para preservar la API. Todas las tareas quedan sin marcar hasta que Claude las complete y verifique.

## Fase 1: PreparaciÃ³n

**Objetivo**: establecer el inventario exacto, pruebas de referencia y reglas de alcance antes de borrar archivos.

- [X] T001 Revisar y completar `matriz-trazabilidad.md` en `specs/0095-eliminar-aplicaciones-antiguas/`: incluye una fila por las 168 rutas de `inventario-candidatos.txt` con disposicion, FR/SC y prueba prevista. Validar consumidores en busquedas/imports, añadir rutas faltantes como `.gitattributes`, `.env.example` y `Abrir dashboard.bat`, registrar evidencia/decision final y distinguir Garmin Connect de Connect IQ. No borrar hasta cerrar y revisar la matriz.
- [X] T002 Registrar baseline de contratos OpenAPI, respuestas sintÃ©ticas de `/api/v1/dashboard` y `/api/v1/vistas`, ETag/cache y build React conectado en `specs/0095-eliminar-aplicaciones-antiguas/evidencias/baseline.md`, sin usar `.env`, `.garmin_tokens`, PostgreSQL real o datos personales.
- [X] T003 Actualizar primero `.specify/memory/constitution.md` a v5.0.0 segÃºn FR-013: sustituir el principio VI de salidas mÃºltiples por React conectado Ãºnico y reformular VII hacia validaciÃ³n API/React; registrar aprobaciÃ³n y motivos antes de retirar cualquier consumidor legacy.

---

## Fase 2: Base conectada (bloquea US1 y US2)

**Objetivo**: proteger cÃ¡lculos y contratos conectados antes de retirar la infraestructura de distribuciÃ³n.

- [X] T004 AÃ±adir o ajustar pruebas con fixtures sintÃ©ticos en `backend/tests/integration/test_vistas.py` y `backend/tests/contract/test_dashboard.py` para fijar la forma de `/api/v1/vistas`, `/api/v1/dashboard`, `version`, `generated_at`, estados parciales y errores.
- [X] T005 Extraer en `backend/app/services/` la proyecciÃ³n conectada hoy servida mediante `snapshot_service.offline`, actualizar `backend/app/services/vistas_service.py` y `backend/app/services/dashboard_service.py` si hace falta, y dejar pruebas que demuestren que la respuesta API no depende de un distribuidor offline.
- [X] T006 Revisar `backend/app/domain/entities.py`, `backend/app/domain/ports.py`, `backend/app/services/snapshot_service.py` y sus consumidores; retirar abstracciones de persistencia snapshot solo si no tienen uso conectado, y conservar los cÃ¡lculos del backend y sus pruebas golden.
- [X] T007 Verificar que `backend/app/api/v1/`, `backend/app/api/app.py`, `docs/openapi-v1.json` y `frontend/src/api/generated/` conservan rutas/esquemas; mantener cachÃ© temporal, ETag e invalidaciones cubiertos por `backend/tests/` y `frontend/tests/integration/api/`.

**Punto de control**: contrato y cÃ¡lculo conectados fijados por pruebas; no se ha eliminado ningÃºn distribuidor ni Ã¡rbol de cliente antes de este punto.

---

## Fase 3: Historia 1 - Usar Ãºnicamente React conectado (Prioridad: P1)

**Objetivo**: eliminar la fuente offline del frontend manteniendo las diez secciones, su diseÃ±o premium y el comportamiento conectado.

**Prueba independiente**: `npm run api:check`, `typecheck`, `lint`, `format:check`, `test`, `build` y `test:e2e` con mocks de API; abrir las diez rutas con estados completos, parciales, vacÃ­o, carga y error.

- [X] T008 Eliminar el proveedor y selecciÃ³n de datos snapshot de `frontend/src/data/snapshot.ts`, `frontend/src/data/source.ts`, `frontend/src/data/context.ts` y `frontend/src/app/config.ts`; ajustar `frontend/src/main.tsx` para usar solo la fuente conectada y conservar `frontend/src/data/connected.ts`.
- [X] T009 Retirar el control exclusivo offline de `frontend/src/components/common/OfflineIndicator.tsx` y limpiar estados/configuraciÃ³n de distribuciÃ³n de `frontend/src/components/layout/AppLayout.tsx`, `frontend/src/components/common/States.tsx` y componentes consumidores, manteniendo errores reales de API.
- [X] T010 Eliminar `build:offline`, `pack:offline`, `frontend/scripts/pack-offline.mjs`, `frontend/scripts/pack-offline.d.mts`, pruebas de `file://` y empaquetado offline en `frontend/package.json`, `frontend/package-lock.json`, `frontend/vite.config.ts` y `frontend/tests/`; conservar fixtures y estados genÃ©ricos aÃºn usados.
- [X] T011 Actualizar `frontend/montaje.py` para que solo construya la salida conectada o retirarlo si `rg` demuestra que no queda consumidor; mantener configuraciÃ³n local de API sin incrustar datos deportivos ni borrar distros mediante operaciones no acotadas.
- [X] T012 Adaptar `frontend/tests/e2e/full-regression.spec.ts`, pruebas de datos/fuentes, Vitest y Playwright para comprobar diez secciones, temas, accesibilidad axe y errores sin FastAPI disponible; eliminar Ãºnicamente los casos que verifican apertura offline por `file://`.
- [X] T013 Confirmar con pruebas de `frontend/tests/integration/api/etagCache.test.ts` y componentes de datos que TanStack Query, ETag, cachÃ© temporal e invalidaciÃ³n siguen activos tras retirar el selector de fuentes.

**Punto de control**: React conectado compila y supera sus pruebas con fixtures; no existe proveedor ni distribuciÃ³n offline en el frontend.

---

## Fase 4: Historia 2 - Sincronizar Garmin Connect sin generar distribuciones (Prioridad: P1)

**Objetivo**: retirar productos y generadores manteniendo sync Garmin Connect y procesos diarios separados.

**Prueba independiente**: prueba de sincronizaciÃ³n simulada y flujo de lanzamiento interceptado; no genera ni instala artefactos.

- [X] T014 Eliminar el render/export HTML y escrituras `dashboard.html`, `apk/www/index.html`, JSON Android y JSON Connect IQ de `backend/app/cli/generar_dashboard.py`; eliminar el CLI si no queda ninguna responsabilidad conectada y mover cualquier comprobaciÃ³n vigente a `comprobar.py`/tests dedicados.
- [X] T015 Eliminar `backend/app/integrations/snapshot_files.py`, `backend/app/services/watch_snapshot.py` y funciones exportadoras de `backend/app/cli/generar_dashboard.py` cuando T001 confirme que sus Ãºnicos consumidores son apps retiradas; actualizar pruebas de `backend/tests/integration/test_snapshots.py` sin retirar casos de cÃ¡lculo/vistas.
- [X] T016 Convertir `backend/app/cli/dashboard_al_dia.py`, `run_sync.bat` y `Actualizar dashboard.bat` en un flujo de sincronizaciÃ³n Garmin Connect separado que solo invoque sync/details; preservar `garmin_sync.py`, `garmin_details.py`, auth, logs existentes y salvaguarda de no borrar actividades.
- [X] T017 Separar procesos en `backend/app/cli/servidor_local.py`, `Abrir dashboard.bat`, scripts `frontend/` y documentaciÃ³n de uso: arranque API, arranque React, build React, sync Garmin y pruebas deben poder ejecutarse por separado; no crear capas/frameworks nuevos.
- [X] T018 Retirar completamente los Ã¡rboles versionados `apk/`, `android/` y `connectiq/`, sus lockfiles/wrappers/scripts/recursos/manifiestos y dependencias exclusivas tras comprobar en `matriz-trazabilidad.md` que los consumidores y pruebas fueron atendidos.
- [X] T019 Eliminar el skill operativo de actualizaciÃ³n acoplado a generaciÃ³n en `.claude/skills/dashboard-al-dia/SKILL.md` y sus referencias; actualizar `.agents/skills/` Ãºnicamente si contienen instrucciones operativas afectadas, sin editar artefactos generados por Spec Kit.
- [X] T020 AÃ±adir pruebas sintÃ©ticas de sync en `backend/tests/integration/test_sync.py` y verificaciones de scripts en `frontend/tests/test_lanzadores_bat.py` para demostrar que la sincronizaciÃ³n conserva actividades/mÃ©tricas admitidas y nunca invoca generadores, empaquetadores ni instaladores de las aplicaciones retiradas.

**Punto de control**: Garmin Connect sincroniza por el flujo Python existente; no existen consumidores operativos Cordova, Kotlin/Compose ni Connect IQ.

---

## Fase 5: Historia 3 - Mantener herramientas, cÃ¡lculo y documentaciÃ³n vigentes (Prioridad: P2)

**Objetivo**: limpiar todos los consumidores y referencias sin perder cÃ¡lculos compartidos, Swagger ni trazabilidad.

**Prueba independiente**: matriz completa, pruebas golden, guardas de arquitectura, CI, bÃºsqueda final y documentaciÃ³n alineada.

- [X] T021 Aplicar la matriz de `ui/actividad.js`, `ui/agenda.js`, `ui/articulos.js`, `ui/comparar.js`, `ui/comparar_pruebas.js`, `ui/comprobar_coherencia.js`, `ui/forma.js`, `ui/formato.js`, `ui/nutricion.js`, `ui/peso.js`, `ui/plan.js`, `ui/resumen.js`, `ui/salud.js` y `ui/tipos.js`: mantener o migrar los mÃ³dulos que usa Python/pruebas y eliminar duplicados/exclusivos de apps solo con equivalencia comprobada.
- [X] T022 Retirar `ui/exportar_app.js` y sus pruebas/exportaciones exclusivas; reubicar `ui/vendor/swagger-ui/` con `LICENSE`, `NOTICE`, README, bundle y CSS a la ubicaciÃ³n aprobada en `backend/app/api/app.py`, manteniendo rutas locales probadas por `backend/tests/contract/test_openapi.py`.
- [X] T023 Retirar de `comprobar.py` modos/verificadores exclusivos `apk`, `android`, paridad y `connectiq`, ademÃ¡s de checks HTML/distribuciÃ³n obsoletos; conservar modos generales y aÃ±adir comprobaciÃ³n de dependencias/rutas retiradas con allowlist explÃ­cita para la integraciÃ³n `garminconnect`, fixtures/historial y soporte Android futuro de Capacitor.
- [X] T024 Actualizar `.github/workflows/ci.yml`, `ci/`, `.gitignore`, `.gitattributes`, `.env.example`, hooks y scripts vigentes para eliminar herramientas/artefactos antiguos, quitar `build:offline` de CI y ejecutar solo sync simulado, API, React conectado, tests, accesibilidad y guardas.
- [X] T025 Revisar y actualizar `.claude/rules/`, `.claude/launch.json`, `.agents/`, `.specify/templates/`, `CLAUDE.md` y `AGENTS.md` donde documenten flujos retirados; eliminar `.claude/rules/connectiq.md` si la matriz confirma que es exclusivamente operativo, y preservar reglas SDD/Git/privacidad.
- [X] T026 Marcar en `specs/0032-*`, `0033-*`, `0034-*`, `0035-*` y `0059-*` la retirada/sustituciÃ³n pertinente sin borrar ni reescribir historia, conforme a `comprobar.py specs`.
- [X] T027 Documentar en `specs/0089-*` y `0093-*` que la decisiÃ³n de distribuciÃ³n offline queda sustituida parcialmente por 0095, preservando el resto de la historia y sin reescribir Git history.
- [X] T028 Actualizar `docs/fuente/historial.json`, referencias de arquitectura y `CHANGELOG.md`; ejecutar `python docs/generar.py` con `.venv` para regenerar `docs/ingenieria-inversa.html` desde las fuentes, sin editar el HTML generado manualmente.
- [ ] T029 Actualizar `matriz-trazabilidad.md` con hash de la revisiÃ³n final y resultado por ruta; demostrar que no quedan imports, rutas ni comandos operativos obsoletos y explicar cada coincidencia residual histÃ³rica o legÃ­tima.

**Punto de control**: todos los archivos de `ui/` tienen disposiciÃ³n; Swagger y Garmin Connect funcionan; CI y documentaciÃ³n solo describen arquitectura vigente.

---

## Fase 6: Registro, validaciÃ³n y cierre (fija y adaptada a la arquitectura aprobada)

**Objetivo**: demostrar criterios de Ã©xito sin ejecutar las salidas eliminadas ni usar datos reales.

- [ ] T030 Ejecutar suites backend unit/integration/contract/performance con fixtures, sync simulada, health, OpenAPI/Swagger, vistas, cachÃ©/ETag, golden tests y cÃ¡lculos; registrar cada comando/resultado en `specs/0095-eliminar-aplicaciones-antiguas/informe-final.md`.
- [ ] T031 Ejecutar `npm ci`, `api:check`, `typecheck`, `lint`, `format:check`, `test`, `build` y `test:e2e`; verificar con Playwright/axe las diez secciones, temas y estados de datos/error con fixtures en `informe-final.md`.
- [ ] T032 Ejecutar `.venv\Scripts\python.exe comprobar.py ci`, `specs`, `docs`, `reglas`, `git`, topologÃ­a y contrato; corregir desajustes y registrar evidencia en `informe-final.md`.
- [ ] T033 Revisar en navegador Swagger local y React conectado, consola sin errores, navegaciÃ³n por diez pestaÃ±as, responsive y accesibilidad; no abrir el dashboard del usuario ni sincronizar Garmin real; registrar lÃ­mites manuales en `informe-final.md`.
- [ ] T034 Confirmar guardas anti-regresiÃ³n retiradas, revisar el diff completo, `git status`, dependencias y lockfiles; emitir `handoff.md` para auditorÃ­a independiente por Codex solo tras revisiÃ³n de Claude.
- [ ] T035 Completar `docs/criterios.md` para SC-001â€¦SC-008, historial de docs, estados de pendientes y `spec.md`; cerrar la spec Ãºnicamente despuÃ©s de auditorÃ­a independiente aprobada y aprobaciÃ³n final del propietario.

## Dependencias y orden

- Preparacion T001, T002 y T003 antes de cualquier retirada.
- Base conectada T004â€“T007 antes de historias US1 y US2.
- US1 T008â€“T013 y US2 T014â€“T020 dependen de la base; T014/T015 deben preceder al borrado de Ã¡rboles de clientes T018.
- US3 T021â€“T029 depende de inventario y de conocer consumidores despuÃ©s de retirar clientes; T022 mantiene Swagger explÃ­citamente.
- ValidaciÃ³n/cierre T030â€“T035 solo con todas las historias completas.
- No se identifican tareas paralelas marcadas `[P]`: la mayorÃ­a comparten contratos, scripts o referencias globales; la matriz T001 establecerÃ¡ subgrupos seguros si procede.

## Estrategia de implementaciÃ³n

Primero proteger y desacoplar la API conectada; despuÃ©s eliminar el modo offline React y los consumidores/exportadores; retirar los Ã¡rboles de aplicaciones solo cuando sus dependencias estÃ©n atendidas; finalmente limpiar controles/documentaciÃ³n y ejecutar CI sintÃ©tica. Cada bloque se commitea con Conventional Commit en `refactor/0095-eliminar-aplicaciones-antiguas`. Claude no inicia hasta que el propietario apruebe tambiÃ©n `plan.md`.
