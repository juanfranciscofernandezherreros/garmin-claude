---
description: "Tareas de la spec 0095"
---

# Tareas: Retirada definitiva de aplicaciones antiguas

**Entrada**: `spec.md`, `plan.md`, `research.md`, `quickstart.md` e `inventario-candidatos.txt` de esta carpeta.

**Requisitos previos**: spec aprobada (registrada); aprobación del plan requerida antes de iniciar cualquier tarea de implementación.

**Pruebas**: fixtures sintéticos exclusivamente; comandos y escenarios detallados en `quickstart.md`. No se accede a Garmin real ni a PostgreSQL real.

**Organización**: por historia de usuario, con una fase fundacional para preservar la API. Todas las tareas quedan sin marcar hasta que Claude las complete y verifique.

## Fase 1: Preparación

**Objetivo**: establecer el inventario exacto, pruebas de referencia y reglas de alcance antes de borrar archivos.

- [ ] T001 Crear `matriz-trazabilidad.md` en `specs/0095-eliminar-aplicaciones-antiguas/` con una fila por las 168 rutas de `inventario-candidatos.txt` más `.gitattributes`, `.env.example`, `Abrir dashboard.bat` y rutas adicionales encontradas. Registrar presencia de la referencia, consumidor, categoría (retirar/actualizar/conservar/migrar/histórico), disposición final, FR/SC y prueba; distinguir Garmin Connect de Connect IQ. No borrar hasta que la matriz esté completa y revisable.
- [ ] T002 Registrar baseline de contratos OpenAPI, respuestas sintéticas de `/api/v1/dashboard` y `/api/v1/vistas`, ETag/cache y build React conectado en `specs/0095-eliminar-aplicaciones-antiguas/evidencias/baseline.md`, sin usar `.env`, `.garmin_tokens`, PostgreSQL real o datos personales.

---

## Fase 2: Base conectada (bloquea US1 y US2)

**Objetivo**: proteger cálculos y contratos conectados antes de retirar la infraestructura de distribución.

- [ ] T003 Añadir o ajustar pruebas con fixtures sintéticos en `backend/tests/integration/test_vistas.py` y `backend/tests/contract/test_dashboard.py` para fijar la forma de `/api/v1/vistas`, `/api/v1/dashboard`, `version`, `generated_at`, estados parciales y errores.
- [ ] T004 Extraer en `backend/app/services/` la proyección conectada hoy servida mediante `snapshot_service.offline`, actualizar `backend/app/services/vistas_service.py` y `backend/app/services/dashboard_service.py` si hace falta, y dejar pruebas que demuestren que la respuesta API no depende de un distribuidor offline.
- [ ] T005 Revisar `backend/app/domain/entities.py`, `backend/app/domain/ports.py`, `backend/app/services/snapshot_service.py` y sus consumidores; retirar abstracciones de persistencia snapshot solo si no tienen uso conectado, y conservar los cálculos del backend y sus pruebas golden.
- [ ] T006 Verificar que `backend/app/api/v1/`, `backend/app/api/app.py`, `docs/openapi-v1.json` y `frontend/src/api/generated/` conservan rutas/esquemas; mantener caché temporal, ETag e invalidaciones cubiertos por `backend/tests/` y `frontend/tests/integration/api/`.

**Punto de control**: contrato y cálculo conectados fijados por pruebas; no se ha eliminado ningún distribuidor ni árbol de cliente antes de este punto.

---

## Fase 3: Historia 1 - Usar únicamente React conectado (Prioridad: P1)

**Objetivo**: eliminar la fuente offline del frontend manteniendo las diez secciones, su diseño premium y el comportamiento conectado.

**Prueba independiente**: `npm run api:check`, `typecheck`, `lint`, `format:check`, `test`, `build` y `test:e2e` con mocks de API; abrir las diez rutas con estados completos, parciales, vacío, carga y error.

- [ ] T007 Eliminar el proveedor y selección de datos snapshot de `frontend/src/data/snapshot.ts`, `frontend/src/data/source.ts`, `frontend/src/data/context.ts` y `frontend/src/app/config.ts`; ajustar `frontend/src/main.tsx` para usar solo la fuente conectada y conservar `frontend/src/data/connected.ts`.
- [ ] T008 Retirar el control exclusivo offline de `frontend/src/components/common/OfflineIndicator.tsx` y limpiar estados/configuración de distribución de `frontend/src/components/layout/AppLayout.tsx`, `frontend/src/components/common/States.tsx` y componentes consumidores, manteniendo errores reales de API.
- [ ] T009 Eliminar `build:offline`, `pack:offline`, `frontend/scripts/pack-offline.mjs`, `frontend/scripts/pack-offline.d.mts`, pruebas de `file://` y empaquetado offline en `frontend/package.json`, `frontend/package-lock.json`, `frontend/vite.config.ts` y `frontend/tests/`; conservar fixtures y estados genéricos aún usados.
- [ ] T010 Actualizar `frontend/montaje.py` para que solo construya la salida conectada o retirarlo si `rg` demuestra que no queda consumidor; mantener configuración local de API sin incrustar datos deportivos ni borrar distros mediante operaciones no acotadas.
- [ ] T011 Adaptar `frontend/tests/e2e/full-regression.spec.ts`, pruebas de datos/fuentes, Vitest y Playwright para comprobar diez secciones, temas, accesibilidad axe y errores sin FastAPI disponible; eliminar únicamente los casos que verifican apertura offline por `file://`.
- [ ] T012 Confirmar con pruebas de `frontend/tests/integration/api/etagCache.test.ts` y componentes de datos que TanStack Query, ETag, caché temporal e invalidación siguen activos tras retirar el selector de fuentes.

**Punto de control**: React conectado compila y supera sus pruebas con fixtures; no existe proveedor ni distribución offline en el frontend.

---

## Fase 4: Historia 2 - Sincronizar Garmin Connect sin generar distribuciones (Prioridad: P1)

**Objetivo**: retirar productos y generadores manteniendo sync Garmin Connect y procesos diarios separados.

**Prueba independiente**: prueba de sincronización simulada y flujo de lanzamiento interceptado; no genera ni instala artefactos.

- [ ] T013 Eliminar el render/export HTML y escrituras `dashboard.html`, `apk/www/index.html`, JSON Android y JSON Connect IQ de `backend/app/cli/generar_dashboard.py`; eliminar el CLI si no queda ninguna responsabilidad conectada y mover cualquier comprobación vigente a `comprobar.py`/tests dedicados.
- [ ] T014 Eliminar `backend/app/integrations/snapshot_files.py`, `backend/app/services/watch_snapshot.py` y funciones exportadoras de `backend/app/cli/generar_dashboard.py` cuando T001 confirme que sus únicos consumidores son apps retiradas; actualizar pruebas de `backend/tests/integration/test_snapshots.py` sin retirar casos de cálculo/vistas.
- [ ] T015 Convertir `backend/app/cli/dashboard_al_dia.py`, `run_sync.bat` y `Actualizar dashboard.bat` en un flujo de sincronización Garmin Connect separado que solo invoque sync/details; preservar `garmin_sync.py`, `garmin_details.py`, auth, logs existentes y salvaguarda de no borrar actividades.
- [ ] T016 Separar procesos en `backend/app/cli/servidor_local.py`, `Abrir dashboard.bat`, scripts `frontend/` y documentación de uso: arranque API, arranque React, build React, sync Garmin y pruebas deben poder ejecutarse por separado; no crear capas/frameworks nuevos.
- [ ] T017 Retirar completamente los árboles versionados `apk/`, `android/` y `connectiq/`, sus lockfiles/wrappers/scripts/recursos/manifiestos y dependencias exclusivas tras comprobar en `matriz-trazabilidad.md` que los consumidores y pruebas fueron atendidos.
- [ ] T018 Eliminar el skill operativo de actualización acoplado a generación en `.claude/skills/dashboard-al-dia/SKILL.md` y sus referencias; actualizar `.agents/skills/` únicamente si contienen instrucciones operativas afectadas, sin editar artefactos generados por Spec Kit.
- [ ] T019 Añadir pruebas sintéticas en `backend/tests/` y verificaciones de scripts para demostrar que la sincronización conserva actividades/métricas admitidas y nunca invoca generadores, empaquetadores ni instaladores de las aplicaciones retiradas.

**Punto de control**: Garmin Connect sincroniza por el flujo Python existente; no existen consumidores operativos Cordova, Kotlin/Compose ni Connect IQ.

---

## Fase 5: Historia 3 - Mantener herramientas, cálculo y documentación vigentes (Prioridad: P2)

**Objetivo**: limpiar todos los consumidores y referencias sin perder cálculos compartidos, Swagger ni trazabilidad.

**Prueba independiente**: matriz completa, pruebas golden, guardas de arquitectura, CI, búsqueda final y documentación alineada.

- [ ] T020 Aplicar la matriz de `ui/actividad.js`, `agenda.js`, `articulos.js`, `comparar.js`, `comparar_pruebas.js`, `comprobar_coherencia.js`, `forma.js`, `formato.js`, `nutricion.js`, `peso.js`, `plan.js`, `resumen.js`, `salud.js` y `tipos.js`: mantener o migrar los módulos que usa Python/pruebas y eliminar duplicados/exclusivos de apps solo con equivalencia comprobada.
- [ ] T021 Retirar `ui/exportar_app.js` y sus pruebas/exportaciones exclusivas; reubicar `ui/vendor/swagger-ui/` con `LICENSE`, `NOTICE`, README, bundle y CSS a la ubicación aprobada en `backend/app/api/app.py`, manteniendo rutas locales probadas por `backend/tests/contract/test_openapi.py`.
- [ ] T022 Retirar de `comprobar.py` modos/verificadores exclusivos `apk`, `android`, paridad y `connectiq`, además de checks HTML/distribución obsoletos; conservar modos generales y añadir comprobación de dependencias/rutas retiradas con allowlist explícita para la integración `garminconnect`, fixtures/historial y soporte Android futuro de Capacitor.
- [ ] T023 Actualizar `.github/workflows/ci.yml`, `ci/`, `.gitignore`, `.gitattributes`, `.env.example`, hooks y scripts vigentes para eliminar herramientas/artefactos antiguos, quitar `build:offline` de CI y ejecutar solo sync simulado, API, React conectado, tests, accesibilidad y guardas.
- [ ] T024 Revisar y actualizar `.claude/rules/`, `.claude/launch.json`, `.agents/`, `.specify/templates/`, `CLAUDE.md` y `AGENTS.md` donde documenten flujos retirados; eliminar `.claude/rules/connectiq.md` si la matriz confirma que es exclusivamente operativo, y preservar reglas SDD/Git/privacidad.
- [ ] T025 Actualizar la constitución `.specify/memory/constitution.md` a 5.0.0: reemplazar principio VI por React conectado único sin salidas legacy; reformular VII hacia validación API/React y registrar sincronización de cambio/versionado. Alinear `ARQUITECTURA.md`, `README.md`, `backend/README.md`, `frontend/README.md`, `specs/README.md`, `docs/criterios.md` y docs operativas.
- [ ] T026 Marcar en `specs/0032-*`, `0033-*`, `0034-*`, `0035-*` y `0059-*` la retirada/sustitución pertinente sin borrar historia; documentar en `specs/0089-*` y `0093-*` que su decisión de distribución queda sustituida parcialmente por 0095. No reescribir Git history ni tocar contenido histórico no necesario.
- [ ] T027 Actualizar `docs/fuente/historial.json`, referencias de arquitectura y `CHANGELOG.md`; ejecutar `python docs/generar.py` con `.venv` para regenerar `docs/ingenieria-inversa.html` desde las fuentes, sin editar el HTML generado manualmente.
- [ ] T028 Actualizar `matriz-trazabilidad.md` con hash de la revisión final y resultado por ruta; demostrar que no quedan imports, rutas ni comandos operativos obsoletos y explicar cada coincidencia residual histórica o legítima.

**Punto de control**: todos los archivos de `ui/` tienen disposición; Swagger y Garmin Connect funcionan; CI y documentación solo describen arquitectura vigente.

---

## Fase 6: Registro, validación y cierre (fija y adaptada a la arquitectura aprobada)

**Objetivo**: demostrar criterios de éxito sin ejecutar las salidas eliminadas ni usar datos reales.

- [ ] T029 Ejecutar suites backend unit/integration/contract/performance con fixtures, sync simulada, health, OpenAPI/Swagger, vistas, caché/ETag, golden tests y cálculos; registrar cada comando/resultado en `specs/0095-eliminar-aplicaciones-antiguas/informe-final.md`.
- [ ] T030 Ejecutar `npm ci`, `api:check`, `typecheck`, `lint`, `format:check`, `test`, `build` y `test:e2e`; verificar con Playwright/axe las diez secciones, temas y estados de datos/error con fixtures en `informe-final.md`.
- [ ] T031 Ejecutar `.venv\Scripts\python.exe comprobar.py ci`, `specs`, `docs`, `reglas`, `git`, topología y contrato; corregir desajustes y registrar evidencia en `informe-final.md`.
- [ ] T032 Revisar en navegador Swagger local y React conectado, consola sin errores, navegación por diez pestañas, responsive y accesibilidad; no abrir el dashboard del usuario ni sincronizar Garmin real; registrar límites manuales en `informe-final.md`.
- [ ] T033 Confirmar guardas anti-regresión retiradas, revisar el diff completo, `git status`, dependencias y lockfiles; emitir `handoff.md` para auditoría independiente por Codex solo tras revisión de Claude.
- [ ] T034 Completar `docs/criterios.md` para SC-001…SC-008, historial de docs, estados de pendientes y `spec.md`; cerrar la spec únicamente después de auditoría independiente aprobada y aprobación final del propietario.

## Dependencias y orden

- Preparación T001–T002 antes de cualquier retirada.
- Base conectada T003–T006 antes de historias US1 y US2.
- US1 T007–T012 y US2 T013–T019 dependen de la base; T013/T014 deben preceder al borrado de árboles de clientes T017.
- US3 T020–T028 depende de inventario y de conocer consumidores después de retirar clientes; T021 mantiene Swagger explícitamente.
- Validación/cierre T029–T034 solo con todas las historias completas.
- No se identifican tareas paralelas marcadas `[P]`: la mayoría comparten contratos, scripts o referencias globales; la matriz T001 establecerá subgrupos seguros si procede.

## Estrategia de implementación

Primero proteger y desacoplar la API conectada; después eliminar el modo offline React y los consumidores/exportadores; retirar los árboles de aplicaciones solo cuando sus dependencias estén atendidas; finalmente limpiar controles/documentación y ejecutar CI sintética. Cada bloque se commitea con Conventional Commit en `refactor/0095-eliminar-aplicaciones-antiguas`. Claude no inicia hasta que el propietario apruebe también `plan.md`.
