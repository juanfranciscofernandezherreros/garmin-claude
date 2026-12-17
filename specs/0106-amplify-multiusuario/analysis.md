# Análisis de coherencia SDD — Spec 0106

**Fecha**: 2026-12-17. **Resultado**: favorable para preparar la transferencia de implementación local, con condiciones de cierre y apertura expresas. No es una auditoría de código, una validación de AWS ni una certificación de coste o privacidad.

## Resumen

Se ejecutó el script oficial de prerrequisitos de Spec Kit con spec y tareas obligatorias y se revisaron las tres piezas, el modelo, los contratos, costes y la constitución 11.0.0. Las 65 tareas son consecutivas, están pendientes y tienen referencias; 18/18 FR y 10/10 SC disponen de tareas. La cobertura documental no acredita ejecución. No se detectó omisión funcional que bloquee la preparación de la implementación local.

## Hallazgos y condiciones

| ID | Categoría | Gravedad | Ubicación | Hallazgo / recomendación |
|---|---|---|---|---|
| C1 | Precondición técnica | Alta (apertura) | plan A/B/F, T004/T057, data-model | Verificar rol no propietario ni BYPASSRLS o FORCE RLS efectivo en el proveedor. Sin evidencia, mantener registro cerrado; nunca sustituir por filtros únicamente. |
| C2 | Precondición económica | Alta (apertura) | FR-015/016, costes, T005/T043/T047/T058 | Cupos y alias son hipótesis. El propietario debe acreditar coste de todas las dependencias, incluida la cuenta compartida. Cierre por defecto si falta evidencia. |
| C3 | Regresión / constitución | Alta (ruta afectada) | contrato de operaciones, T002/T038 | El POST de recálculo requiere comprobar discrepancia entre escritura Garmin en nube y principio II; mantener límite constitucional y consultar antes de alterar comportamiento previo no cubierto. |
| C4 | Gobierno | Media | SC-010, T064/T065, puerta G | Diferenciar el veredicto técnico de auditoría y CI de la autorización externa de apertura. No marcar el criterio completo como logrado mientras falte esa autorización; no abrir desde una tarea. |
| C5 | Entorno | Media | T001/T056, quickstart | La copia de planificación es Linux; no dispone del intérprete Windows oficial. Se comprobó estructura y referencias sin ejecutar comprobaciones Python del producto. El receptor debe validar transferencia y CI en el entorno acordado. |

## Cobertura de requisitos

| Requisito | Tareas vinculadas |
|---|---|
| FR-001 | T020, T021, T022, T023, T024, T025, T045, T061 |
| FR-002 | T003, T007, T008, T016, T019, T020, T022, T023, T025, T061 |
| FR-003 | T002, T008, T013, T014, T016, T017, T018, T019, T020, T022, T023, T025, T026, T030, T031, T035, T039, T049, T055, T061 |
| FR-004 | T002, T004, T007, T011, T012, T013, T014, T015, T016, T017, T018, T019, T026, T028, T029, T030, T035, T048, T049, T050, T051, T054, T055, T057, T061 |
| FR-005 | T003, T012, T014, T015, T017, T019, T026, T028, T034, T035, T050, T051, T059, T061 |
| FR-006 | T003, T009, T026, T027, T029, T031, T032, T033, T035, T059, T061 |
| FR-007 | T009, T026, T027, T029, T030, T031, T032, T033, T035, T049, T052, T059, T061 |
| FR-008 | T002, T017, T018, T030, T031, T033, T036, T037, T038, T039, T040, T043, T044, T061 |
| FR-009 | T033, T036, T037, T039, T040, T061, T062 |
| FR-010 | T002, T007, T008, T011, T012, T015, T016, T019, T026, T027, T035, T038, T043, T060, T061 |
| FR-011 | T002, T004, T008, T013, T014, T015, T017, T019, T035, T036, T038, T060, T061 |
| FR-012 | T010, T016, T017, T018, T020, T021, T022, T023, T024, T025, T031, T034, T036, T037, T039, T042, T044, T045, T046, T048, T049, T050, T051, T052, T054, T057, T059, T061 |
| FR-013 | T009, T045, T048, T050, T051, T052, T053, T054, T058, T059, T061 |
| FR-014 | T009, T048, T049, T051, T052, T053, T054, T058, T061 |
| FR-015 | T005, T010, T021, T041, T042, T043, T044, T045, T046, T047, T057, T058, T060, T061, T062 |
| FR-016 | T005, T010, T018, T021, T023, T041, T042, T043, T044, T045, T046, T047, T057, T058, T060, T061 |
| FR-017 | T001, T002, T003, T004, T006, T013, T019, T025, T026, T032, T035, T036, T040, T041, T047, T048, T054, T055, T056, T057, T059, T060, T061, T063, T064, T065 |
| FR-018 | T024, T025, T032, T033, T034, T035, T040, T052, T054, T055, T056, T059, T060, T061, T062 |
| SC-001 | T003, T007, T008, T016, T020, T021, T022, T023, T024, T025, T045, T056, T061, T064 |
| SC-002 | T003, T009, T026, T027, T029, T030, T031, T032, T033, T035, T049, T056, T059, T061, T064 |
| SC-003 | T002, T003, T004, T007, T011, T012, T013, T014, T015, T016, T017, T018, T019, T026, T028, T029, T030, T031, T035, T039, T049, T050, T051, T055, T056, T057, T061, T064 |
| SC-004 | T003, T004, T012, T013, T014, T015, T017, T019, T026, T028, T034, T035, T056, T057, T059, T061, T064 |
| SC-005 | T002, T003, T007, T008, T011, T012, T015, T016, T019, T026, T027, T035, T056, T060, T061, T064 |
| SC-006 | T002, T003, T017, T018, T030, T036, T037, T038, T039, T040, T043, T044, T056, T061, T064 |
| SC-007 | T005, T010, T018, T021, T041, T042, T043, T044, T045, T046, T047, T056, T057, T058, T061, T064 |
| SC-008 | T009, T048, T049, T050, T051, T052, T053, T054, T056, T058, T061, T064 |
| SC-009 | T024, T025, T032, T033, T035, T040, T052, T054, T056, T059, T061, T064 |
| SC-010 | T001, T004, T006, T019, T032, T047, T053, T055, T056, T057, T058, T060, T061, T062, T063, T064, T065 |

## Trazabilidad de campos

Se listan los campos explícitos de identidad y claves que cambian o se usan para aislamiento; el inventario general de columnas/triggers queda sujeto a T002/T015. Los identificadores lógicos del modelo no imponen nombres físicos nuevos. Las referencias señalan al apartado canónico; no se ha ejecutado SQL.

| Campo | Apartado de data-model.md | Tareas |
|---|---|---|
| `auth.user.email` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T016 |
| `auth.user.emailVerified` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T016 |
| `auth.user.id` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T016 |
| `garmin.actividades.id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.actividades.user_id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.admision_cuenta.interruptor` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T010, T042 |
| `garmin.admision_cuenta.limites` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T010, T042 |
| `garmin.admision_cuenta.version` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T010, T042 |
| `garmin.bascula.fecha` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.bascula.user_id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.cargas.id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.cargas.user_id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.comidas.id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.comidas.user_id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.cuotas_uso.caducidad` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T010, T042 |
| `garmin.cuotas_uso.clave_opaca` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T010, T042 |
| `garmin.cuotas_uso.contador` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T010, T042 |
| `garmin.cuotas_uso.periodo_utc` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T010, T042 |
| `garmin.cuotas_uso.reserva_consumo` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T010, T042 |
| `garmin.cuotas_uso.unidad` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T010, T042 |
| `garmin.diario.fecha` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.diario.tipo` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.diario.user_id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.identidades.actualizado` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T008 |
| `garmin.identidades.auth_subject` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T008 |
| `garmin.identidades.creado` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T008 |
| `garmin.identidades.estado` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T008, T051 |
| `garmin.identidades.user_id` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T008 |
| `garmin.importaciones_pdf.id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T012 |
| `garmin.importaciones_pdf.user_id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T012 |
| `garmin.metricas.nombre` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.metricas.user_id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.notas.id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.notas.user_id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.perfil_cuenta.fechas` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T009 |
| `garmin.perfil_cuenta.nombre_visible` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T009, T049 |
| `garmin.perfil_cuenta.preferencias` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T009, T049 |
| `garmin.perfil_cuenta.user_id` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T009, T049 |
| `garmin.pesos.fecha` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.pesos.origen` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.pesos.user_id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.plan.clave` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T012 |
| `garmin.plan.seccion` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T012 |
| `garmin.plan.user_id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T012 |
| `garmin.plan_borradores.contenido` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T009, T029 |
| `garmin.plan_borradores.timestamps` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T009 |
| `garmin.plan_borradores.user_id` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T009, T029 |
| `garmin.plan_borradores.version` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T009, T029 |
| `garmin.plan_historial.id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T012 |
| `garmin.plan_historial.user_id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T012 |
| `garmin.plan_sesiones.clave` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T012 |
| `garmin.plan_sesiones.fecha` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T012 |
| `garmin.plan_sesiones.huella` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T012 |
| `garmin.plan_sesiones.id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T012 |
| `garmin.plan_sesiones.origen_id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T012 |
| `garmin.plan_sesiones.user_id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T012 |
| `garmin.privacidad_cuenta.aceptacion_retirada` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T009, T049 |
| `garmin.privacidad_cuenta.fecha` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T009, T049 |
| `garmin.privacidad_cuenta.finalidad` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T009, T049 |
| `garmin.privacidad_cuenta.user_id` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T009, T049 |
| `garmin.privacidad_cuenta.version_aviso` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T009, T049 |
| `garmin.publicaciones_pdf.idempotency_key` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T012 |
| `garmin.publicaciones_pdf.sesion_id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T012 |
| `garmin.publicaciones_pdf.user_id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T012 |
| `garmin.roles.id` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T008 |
| `garmin.roles.name` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T008 |
| `garmin.seguimiento.fecha` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.seguimiento.user_id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T011 |
| `garmin.sesiones_pdf.id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T012 |
| `garmin.sesiones_pdf.importacion_id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T012 |
| `garmin.sesiones_pdf.user_id` | [Modelo](data-model.md#inventario-de-tablas-existentes) | T012 |
| `garmin.supresiones.estado_tecnico` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T009, T051 |
| `garmin.supresiones.fechas` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T009, T051 |
| `garmin.supresiones.id_interno_opaco` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T009, T051 |
| `garmin.users.creado` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T008 |
| `garmin.users.id` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T008 |
| `garmin.users.username` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T008 |
| `garmin.users_roles.role_id` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T008 |
| `garmin.users_roles.user_id` | [Modelo](data-model.md#identidad-y-ciclo-de-vida) | T008 |

## Alineación constitucional

- I/V: no se siembran objetivos ni planificación ajenos; una fuente por usuario.
- II/III: aislamiento de datos, sesiones, secretos, acceso local y coste; sin apertura automática ni tratamiento de salud antes de aprobar el marco correspondiente.
- IV/VI: documentación en español y una web conectada; 0105 sigue separado.
- VII/VIII/IX: CI, pruebas sintéticas, rama del cambio sin push ni despliegue, transferencia a un implementador autorizado y auditoría posterior por un agente que no haya implementado cambios del candidato.

**Métricas**: 65 tareas (0 ejecutadas), 28 claves de requisito con cobertura (100 %), 79 referencias de campo distintas; 0 incompatibilidades constitucionales nuevas en el diseño. Cinco condiciones explícitas (tres altas para sus puertas, dos medias). No se declara cumplido SC-010 ni ningún otro SC.

**Siguiente paso**: elegir Codex o Claude Code como escritor único, validar preflight y comenzar T001, mantener el registro cerrado. El análisis se limita a documentos y no autoriza remediaciones fuera de alcance, acceso real, despliegue, migración ni gasto.

## Actualización por excepción de roles 0106 (2026-12-17)

El propietario aprobó la excepción exclusiva de 0106, documentada en la constitución 12.0.0. Se conservan 65 tareas y cobertura de 28 requisitos. El validador de auditoría actual rechaza a Claude Code por nombre en modo independiente: T006 exige adaptar y ensayar esa regla solo para 0106, comparar contra todos los implementadores declarados, y conservar la regla ordinaria en las demás specs. La auditoría de un candidato implementado por ambos requiere un tercero independiente autorizado; de faltar, se bloquea cierre/integración. No se modifica la aplicación ni el validador en esta fase documental.
