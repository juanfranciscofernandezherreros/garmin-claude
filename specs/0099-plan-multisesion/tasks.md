# Tareas 0099 — PLAN multisesión

**Aprobadas T001–T020 junto con el plan el 2026-12-13.** Claude Code puede empezar por T001 según [handoff.md](handoff.md). No crear ni ejecutar pruebas, CI o validadores sin petición expresa. Los escenarios de quickstart.md son solo referencia.

**Aviso:** en esta spec `[X]` significa **implementada, no verificada**. No se ha ejecutado nada, por orden del propietario (excepción a `AGENTS.md` §6); la verificación de todas sigue pendiente. Véase [handoff.md](handoff.md).

## Fase 1: Preparación

- [X] T001 Revisar los contratos de 0098 en backend/app/services/publicacion_entrenamiento.py y la retención de backend/app/repositories/entrenamientos_pdf.py frente a data-model.md.

## Fase 2: Base (bloquea las historias)

- [X] T002 Crear backend/db/migrations/0099_plan_sesiones.sql y actualizar backend/db/schema.sql con las restricciones de data-model.md para SesionPlan.id, SesionPlan.user_id, SesionPlan.clave, SesionPlan.origen_id, SesionPlan.fecha, SesionPlan.contenido, SesionPlan.estado, SesionPlan.fase, SesionPlan.garmin_id, SesionPlan.creado_en y SesionPlan.actualizado. FR-001–005, FR-009.
- [X] T003 Migrar históricos por clave sin duplicar ni reconstruir pasos en backend/db/migrations/0099_plan_sesiones.sql. Documentar reversión conservando filas en specs/0099-plan-multisesion/data-model.md. FR-013.
- [X] T004 [P] Añadir en backend/app/repositories/training_plan.py lectura por usuario y fecha, con orden estable y sin exponer claves internas. FR-001, FR-008.

## Fase 3: Historia 1 - Conservar la versión confirmada (P1)

Objetivo de aceptación SC-001, SC-002, SC-007 y SC-008. Sesiones editadas recuperables tras la limpieza.

- [X] T005 [US1] Reservar publicación y contenido final en una transacción en backend/app/repositories/entrenamientos_pdf.py. Resolver concurrencia y claves con contenido distinto. FR-002–005.
- [X] T006 [US1] Usar la revisión guardada en backend/app/services/publicacion_entrenamiento.py, persistir fases antes de llamadas y resultados después según data-model.md. FR-002, FR-003, FR-006, FR-007.
- [X] T007 [US1] Separar limpieza temporal y retención del plan en backend/app/repositories/entrenamientos_pdf.py, conservando operaciones inciertas. FR-005.
- [X] T008 [P] [US1] Propagar sesiones en backend/app/services/dashboard_service.py, backend/app/schemas/dashboard.py y backend/app/services/vistas_service.py. Incluir la tabla en backend/app/repositories/huella.py y renovar la instantánea de backend/app/services/dashboard_cache.py. FR-008, FR-009.

## Fase 4: Historia 2 - Consultar todo el día (P1)

Objetivo de aceptación SC-001, SC-005 y SC-006. Todas las fichas deben ser accesibles y cada actividad contará una vez.

- [X] T009 [US2] Crear agrupación diaria en backend/app/domain/calculations/plan_diario.py conservando dia_plan para previsión base y nutrición. Incluir descansos y fechas fuera del intervalo. FR-001, FR-004, FR-008.
- [X] T010 [US2] Resolver correspondencias inequívocas y cumplimiento en backend/app/domain/calculations/plan_semana.py y agenda.py. Separar días, sesiones y kilómetros. FR-011, FR-012.
- [X] T011 [US2] Exponer diasPorFecha, límites y detalle histórico según contracts/vistas.md en backend/app/services/proyeccion_vistas.py y backend/app/schemas/formas.py. Actualizar versión, docs/openapi-v1.json y frontend/src/api/generated/schema.d.ts. FR-008, FR-013.
- [X] T012 [US2] Mostrar recuentos, títulos, procedencia y pendientes en frontend/src/features/plan/Calendario.tsx. Sustituir la selección de la primera actividad por el acceso al día. FR-010.
- [X] T013 [US2] Implementar lista y detalle por identidad en frontend/src/features/fichas/FichaSesion.tsx y useFicha.ts. Preservar fecha, mes, foco, teclado y navegación móvil. FR-010.
- [X] T014 [P] [US2] Consumir el mismo resultado diario en frontend/src/features/hoy/HoyPage.tsx, frontend/src/features/agenda/AgendaPage.tsx y frontend/src/features/plan/Cumplimiento.tsx. FR-011, FR-012.
- [X] T015 [P] [US2] Invalidar vistas tras ambas acciones en frontend/src/features/entrenamientos/RevisionSesion.tsx con frontend/src/api/queryKeys.ts y etagCache.ts. Ofrecer recarga sin reenvío. FR-009.

## Fase 5: Historia 3 - Recuperar una publicación parcial (P1)

Objetivo de aceptación SC-003 y SC-004. Un reintento seguro conserva la identidad y solo programa.

- [X] T016 [US3] Recuperar operaciones por usuario y clave, distinguir fases abandonadas y reservar reintento condicional en backend/app/repositories/entrenamientos_pdf.py y backend/app/services/publicacion_entrenamiento.py. FR-005–007.
- [X] T017 [US3] Exponer estado local recuperable y elegibilidad de reintento en backend/app/api/v1/entrenamientos_pdf.py y backend/app/schemas/entrenamientos_pdf.py. Sin llamadas remotas al consultar. Actualizar docs/openapi-v1.json y frontend/src/api/generated/schema.d.ts. FR-006, FR-007.
- [X] T018 [US3] Recuperar pendientes y mostrar incertidumbre tras recarga en frontend/src/features/entrenamientos/api.ts, EntrenamientosPage.tsx y RevisionSesion.tsx. Impedir reenvíos inciertos. FR-006, FR-007.

## Fase 6: Registro y cierre

- [X] T019 Documentar comportamiento, límites y evidencias disponibles en ARQUITECTURA.md, CHANGELOG.md, docs/criterios.md y specs/README.md. Registrar SC-001–008 sin declarar superado lo no comprobado.
- [X] T020 Registrar pendientes y cierre cuando corresponda en specs/0099-plan-multisesion/spec.md. Preparar handoff.md para auditoría independiente por riesgo crítico. Sin regenerar ingeniería inversa salvo orden expresa.

## Fase 7: Corrección de la auditoría y duplicados (encargo del propietario, 2026-12-13)

- [X] T021 Exigir evidencia de rechazo tras enviar a Garmin y conservar la incertidumbre ante respuestas ilegibles. H01.
- [X] T022 Condicionar el cierre y cada transición al intento, la fase y la caducidad leídos. H02.
- [X] T023 Liberar en la nueva confirmación las reservas caducadas que no llegaron a enviar. H03.
- [X] T024 Impedir la publicación repetida por usuario, fecha y contenido, con índice único, migración y aviso en la web. FR-005, SC-003.
- [X] T025 Propagar la programación incierta y el resultado desconocido a PLAN, Agenda, Hoy y la confirmación. H04.
- [X] T026 Atribuir cumplimiento individual solo con una candidata en ambos sentidos. H05.
- [X] T027 Contrato, documentación y transferencia para la reauditoría.

## Fase 8: Correcciones de la reauditoría

- [X] T028 Bloquear el reintento cuando haya otra publicación no fallida con la misma fecha y contenido. H06.
- [X] T029 Rotular como incierta la programación desconocida en Entrenamientos. H04.
- [X] T030 Renovar la marca de caché al caducar una operación. H07.
- [X] T031 Ofrecer «Ver en PLAN» solo cuando la ficha exista; en curso, actualizar estado. H08.

- [X] T032 Hacer que el aviso de un duplicado en curso siga al estado leído, sin inferir éxito ni fallo por ausencia. H09.
- [X] T033 Si PLAN ya muestra programada la ficha, que mande sobre un pendiente en curso y permitir otra consulta mientras no conste el desenlace. H09.
- [X] T034 Verificar la implementación con datos sintéticos y corregir lo que falle. SC-001–008.

## Dependencias y orden

T001 → T002 → T003/T004 → T005–T008 → T009–T015 → T016–T018 → T019–T020. T008 puede avanzar tras T004. T014 y T015 pueden avanzar tras T011. Entregar las tres historias juntas para no habilitar escrituras sin recuperación.

## Notas

[P] indica trabajo separable. No modificar objetivos deportivos ni programar cargas automáticas.
