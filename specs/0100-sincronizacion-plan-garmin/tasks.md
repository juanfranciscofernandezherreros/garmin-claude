# Tareas: descargar y sincronizar el plan con Garmin

**Entrada**: documentos de diseño de `specs/0100-sincronizacion-plan-garmin/`

**Requisitos previos**: spec y plan aprobados; research.md, data-model.md, contracts/ y quickstart.md.

**Pruebas**: datos sintéticos, PostgreSQL desechable y Garmin simulado. No se usarán Garmin real, base real, `.env`, `.garmin_tokens` ni `data/`.

## Fase 1: Preparación

**Objetivo**: preparar contratos, dobles y estructura sin activar escrituras externas.

- [ ] T001 [P] Añadir las fixtures sintéticas y el doble de Garmin en `backend/tests/fixtures/plan_garmin.py` y `backend/tests/unit/dobles_plan_garmin.py`.
- [ ] T002 [P] Definir los tipos de sesiones, diferencias, operaciones y estados en `backend/app/schemas/plan_garmin.py`.
- [ ] T003 [P] Documentar las rutas y formas de descarga, comparación, estado, preparación, confirmación y resolución en `docs/openapi-v1.json` y `frontend/src/api/generated/schema.d.ts`.
- [ ] T004 [P] Añadir las claves de consulta e invalidación específicas en `frontend/src/api/queryKeys.ts`.

---

## Fase 2: Base (bloquea las historias)

**Objetivo**: persistencia, aislamiento, idempotencia y estados comunes.

- [ ] T005 Crear la migración aditiva según `data-model.md` para `CopiaSesionGarmin.garmin_id`, `CopiaSesionGarmin.estado_detalle`, `DiferenciaPlanGarmin.tipo`, `DiferenciaPlanGarmin.decision`, `OperacionPlanGarmin.estado`, `OperacionPlanGarmin.intento` y `EstadoDescargaPlan` en `backend/db/migrations/0100_plan_garmin.sql` y `backend/db/schema.sql`.
- [ ] T006 Implementar el repositorio según `data-model.md` para `CopiaSesionGarmin.user_id`, `CopiaSesionGarmin.fecha`, `CopiaSesionGarmin.consultada_en` y `EstadoDescargaPlan` en `backend/app/repositories/plan_garmin.py`, filtrado por usuario e intervalo.
- [ ] T007 Implementar el repositorio según `data-model.md` para `DiferenciaPlanGarmin.huella_local`, `DiferenciaPlanGarmin.huella_garmin`, `DiferenciaPlanGarmin.comparada_en`, `OperacionPlanGarmin.confirmada_en`, `OperacionPlanGarmin.resultado_resumido` y sus transiciones condicionadas por usuario, estado e intento en `backend/app/repositories/sincronizacion_plan.py`.
- [ ] T008 [P] Implementar normalización, huellas, equivalencia inequívoca y clasificación de desapariciones sin borrado físico según `DiferenciaPlanGarmin.tipo` y `DiferenciaPlanGarmin.decision` de `data-model.md` en `backend/app/domain/calculations/comparacion_plan.py`.
- [ ] T009 Añadir pruebas de migración, aislamiento, reejecución, unicidad y transiciones inciertas en `backend/tests/integration/test_sincronizacion_plan.py`.

**Punto de control**: la base no duplica sesiones, filtra por usuario y no permite transiciones obsoletas.

---

## Fase 3: Historia 1 - Descargar el plan desde Garmin (Prioridad: P1) — Mínimo viable

**Objetivo**: descargar un intervalo en modo lectura y mostrarlo en PLAN sin escribir en Garmin.

**Prueba independiente**: descargar, repetir, provocar fallo y consultar una copia anterior con el doble Garmin.

- [ ] T010 [US1] Aislar el lector de calendario y mapear sesiones incompletas sin inventar datos en `backend/app/integrations/garmin_plan.py`.
- [ ] T011 [US1] Implementar el caso de uso de descarga, guardado idempotente y conservación de la última copia válida en `backend/app/services/descarga_plan_garmin.py`.
- [ ] T012 [US1] Exponer la operación de descarga y su estado de frescura en `backend/app/api/v1/plan_garmin.py`.
- [ ] T013 [US1] Añadir consulta de sesiones Garmin descargadas al modelo de PLAN en `backend/app/services/vistas_service.py` y `backend/app/services/proyeccion_vistas.py`.
- [ ] T014 [US1] Mostrar origen, frescura, detalle incompleto y acción «Descargar plan desde Garmin» en `frontend/src/features/plan/PlanGarmin.tsx`.
- [ ] T015 [US1] Añadir el cliente y hooks de descarga en `frontend/src/features/plan/api.ts` y `frontend/src/features/plan/usePlanGarmin.ts`.
- [ ] T016 [US1] Cubrir descarga, repetición, fallo conservador y ausencia de escrituras con `backend/tests/contract/test_plan_garmin.py` y `frontend/tests/unit/features/plan/PlanGarmin.test.tsx`.

**Punto de control**: la descarga repetida no duplica, no escribe en Garmin y PLAN identifica la frescura.

---

## Fase 4: Historia 2 - Comparar PLAN y Garmin (Prioridad: P1)

**Objetivo**: clasificar cada diferencia y bloquear equivalencias o cambios ambiguos.

**Prueba independiente**: fixture con coincidencia, solo local, solo Garmin, modificación, cancelación, posible duplicado y conflicto concurrente.

- [ ] T017 [US2] Implementar la comparación por identidad y huella conservadora, separando coincidente, modificación, cancelación, posible duplicado y conflicto en `backend/app/services/comparacion_plan_garmin.py`.
- [ ] T018 [US2] Exponer diferencias, conflictos y decisiones pendientes en `backend/app/api/v1/plan_garmin.py`.
- [ ] T019 [US2] Integrar el cálculo de diferencias con las vistas de PLAN sin sustituir el plan base en `backend/app/services/proyeccion_vistas.py`.
- [ ] T020 [US2] Crear la pantalla de diferencias con filtros, procedencia, estado, dirección prevista y resolución explícita de conservar PLAN, conservar Garmin, conservar ambas o cancelar en `frontend/src/features/plan/ComparacionPlanGarmin.tsx`.
- [ ] T021 [US2] Añadir el cliente y consultas de comparación en `frontend/src/features/plan/api.ts` y `frontend/src/features/plan/usePlanGarmin.ts`.
- [ ] T022 [US2] Cubrir las seis categorías, conflictos, posibles duplicados y aislamiento en `backend/tests/unit/test_comparacion_plan_garmin.py` y `backend/tests/contract/test_plan_garmin.py`.

**Punto de control**: cada diferencia aparece una sola vez y ningún conflicto se resuelve automáticamente.

---

## Fase 5: Historia 3 - Sincronizar con confirmación (Prioridad: P1)

**Objetivo**: aplicar solo cambios seleccionados, con confirmación, idempotencia y protección ante resultados inciertos.

**Prueba independiente**: seleccionar operaciones en ambas direcciones, confirmar parcialmente, interrumpir y repetir.

- [ ] T023 [US3] Implementar la preparación de operaciones y el resumen previo sin llamadas externas en `backend/app/services/sincronizacion_plan.py`.
- [ ] T024 [US3] Implementar la aplicación por diferencia seleccionada, con acciones de crear, actualizar o cancelación lógica, sin borrar físicamente, en `backend/app/services/sincronizacion_plan.py` y `backend/app/repositories/plan_garmin.py`.
- [ ] T025 [US3] Implementar las transiciones previas y posteriores a cada llamada Garmin, incluida la incertidumbre, en `backend/app/services/sincronizacion_plan.py`.
- [ ] T026 [US3] Añadir escrituras Garmin simulables para crear, actualizar o cancelar sesiones, sin borrado físico automático, en `backend/app/integrations/garmin_plan.py`.
- [ ] T027 [US3] Exponer preparación, confirmación y resolución de operaciones inciertas en `backend/app/api/v1/plan_garmin.py`.
- [ ] T028 [US3] Crear el diálogo de confirmación, selección individual, contador y bloqueo de conflictos en `frontend/src/features/plan/SincronizarPlanGarmin.tsx`.
- [ ] T029 [US3] Mostrar progreso y resultado individual sin reenvío automático en `frontend/src/features/plan/EstadoSincronizacion.tsx`.
- [ ] T030 [US3] Invalidar PLAN, comparación y estado tras una aplicación confirmada en `frontend/src/api/queryKeys.ts` y `frontend/src/features/plan/usePlanGarmin.ts`.
- [ ] T031 [US3] Cubrir confirmación parcial, no escritura previa, idempotencia, concurrencia, posibles duplicados, cancelación lógica y resultado incierto en `backend/tests/integration/test_aplicacion_plan_garmin.py`.
- [ ] T032 [US3] Cubrir confirmación, conflictos, interrupción, ausencia de doble envío y acceso a pendientes, conflictos y resultados inciertos en menos de tres acciones, en escritorio y a 375 px, en `frontend/tests/unit/features/plan/SincronizarPlanGarmin.test.tsx` y `frontend/tests/e2e/plan-garmin.spec.ts`.

**Punto de control**: solo se escriben operaciones seleccionadas y confirmadas; las inciertas no se reenvían automáticamente.

---

## Fase 6: Historia 4 - Revisar resultados y recuperar errores (Prioridad: P2)

**Objetivo**: dar trazabilidad y permitir reintentos únicamente seguros.

**Prueba independiente**: consultar historial con éxito, rechazo, error local, error remoto e incertidumbre.

- [ ] T033 [US4] Exponer historial resumido, estado de descarga y operaciones pendientes en `backend/app/api/v1/plan_garmin.py`.
- [ ] T034 [US4] Implementar reintento condicionado solo para rechazos confirmados en `backend/app/services/sincronizacion_plan.py`.
- [ ] T035 [US4] Mostrar historial, mensajes seguros y acciones de recuperación en `frontend/src/features/plan/HistorialSincronizacion.tsx`.
- [ ] T036 [US4] Cubrir reintento seguro, bloqueo de incertidumbre, mensajes sin secretos y aislamiento en `backend/tests/unit/test_sincronizacion_plan.py` y `frontend/tests/unit/features/plan/HistorialSincronizacion.test.tsx`.

**Punto de control**: el usuario puede saber qué ocurrió y recuperar solo lo que sea seguro.

---

## Fase 7: Registro y cierre (fija)

**Objetivo**: coherencia, documentación y verificación final.

- [ ] T037 Ejecutar `comprobar.py coherencia`, `comprobar.py contrato` y las comprobaciones aplicables, en OK.
- [ ] T038 Ejecutar `comprobar.py ci`, pruebas backend y pruebas frontend, sin sincronizar Garmin real.
- [ ] T039 Revisar PLAN y sincronización en navegador, escritorio y 375 px, con ambos temas, teclado, consola limpia y sin scroll horizontal.
- [ ] T040 Actualizar `ARQUITECTURA.md` y `README.md` con cada fichero, flujo y acción nueva.
- [ ] T041 Actualizar `CHANGELOG.md` con la spec, ficheros y verificaciones.
- [ ] T042 Añadir filas de `SC-001` a `SC-011` en `docs/criterios.md`, actualizar `docs/fuente/historial.json`, ejecutar `docs/generar.py` y dejar `comprobar.py specs` y `comprobar.py docs` en OK.
- [ ] T043 Revisar pendientes fuera de alcance en `spec.md`, registrar la verificación en `handoff.md` y cerrar la spec solo cuando todas las comprobaciones estén verificadas.

## Dependencias y orden

- Preparación: T001–T004, en paralelo.
- Base: T005–T009; bloquea todas las historias.
- US1: T010–T016.
- US2: T017–T022, después de T005–T009 y con T013 disponible.
- US3: T023–T032, después de US1 y US2.
- US4: T033–T036, después de US3.
- Registro y cierre: T037–T043, al final.

## Oportunidades de paralelismo

- T001–T004 pueden ejecutarse en paralelo.
- En US1, T010, T014 y T016 pueden avanzar en paralelo tras definir T002.
- En US2, T017, T020 y T022 pueden avanzar en paralelo con el contrato estabilizado.
- En US3, T026, T028 y T032 pueden avanzar en paralelo tras T023.
- En US4, T033 y T035 pueden avanzar en paralelo.

## Estrategia de implementación

1. MVP: T001–T016, descarga de solo lectura visible en PLAN.
2. Comparación: T017–T022, sin escrituras externas.
3. Sincronización segura: T023–T032, con confirmación e incertidumbre.
4. Recuperación, accesibilidad, documentación y cierre: T033–T043.

## Cambio posterior

- [ ] T044 Borrar de verdad (FR-008): borrar la fila en lugar de marcarla, dejar de poner «Cancelada ·» en Garmin y limpiar las ya marcadas.
- [ ] T045 «Conservar ambas» guarda en el plan la sesión de Garmin; lo borrado se puede volver a crear (FR-008).
- [ ] T046 Un solo botón «Sincronizar» (FR-V1 a FR-V3) y borrar la comparación, sus rutas, pantallas y tablas.

## Notas

- `[P]` indica tareas paralelizables.
- `[USn]` vincula cada tarea con una historia de la spec.
- Todas las tareas permanecen `[ ]` hasta verificar su resultado.
- No se ejecuta Garmin real ni se hace push, PR o merge sin autorización específica.
