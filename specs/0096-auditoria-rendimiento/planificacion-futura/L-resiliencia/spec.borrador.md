# Spec candidata L — Backups, restauración y migraciones

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Petición y alcance

Diseñar backup local con política de protección y retención, restaurar a instancia distinta, validar integridad y permisos. Inventariar versiones y migraciones, automatizar orden/idempotencia con rollback o recuperación documentada; excluir destructivas por defecto. Medir RPO/RTO en ensayo, no ejecutar sobre base real sin autorización independiente.

Referencias: 0096/P6. Dependencias: Coordinar K y cambios de esquema autorizados.

## Escenarios de uso y pruebas de aceptación

### Historia 1 — Resiliencia, backups y migraciones

Como propietario, quiero resolver P6 con evidencia verificable y sin deteriorar el comportamiento vigente.

**Dado** un entorno sintético y la línea base identificada, **cuando** se realiza el cambio aprobado y su verificación final, **entonces** se satisfacen SC-001 y los invariantes de la spec.

Prueba independiente: backup de fixture → restaurar en otra instancia → recuentos/checksums → operación API, migración desde versiones sintéticas admitidas, fallo simulado y recuperación. RPO/RTO medidos solo en entorno de prueba.

## Requisitos funcionales

- **FR-001** (P6): DEBE entregar procedimiento reproducible y herramientas locales aprobadas, manifiesto sin datos, informe de recuperación. Ejecutar las unidades P6-A, P6-B, P6-C, P6-D del plan maestro; para una alternativa condicional, justificar decisión con evidencia y aprobación, no fingir implementación.
- **FR-002**: DEBE preservar invariantes, pruebas, privacidad, reproducibilidad y trazabilidad SDD; medir antes/después cuando proceda y registrar limitaciones sin falsear estados.

## Criterios de éxito

- **SC-001** (P6): backup de fixture → restaurar en otra instancia → recuentos/checksums → operación API, migración desde versiones sintéticas admitidas, fallo simulado y recuperación. RPO/RTO medidos solo en entorno de prueba.
- **SC-002**: las verificaciones finales aplicables quedan registradas con comandos, resultados, evidencias y SHA; handoff validado, auditoría independiente y aprobación antes del cierre. Un criterio obligatorio sin verificar no se declara cumplido.

## Datos, límites y supuestos

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

No se incluyen pendientes de otros bloques salvo coordinación explícita; nuevas necesidades se registran como pendientes de la futura spec. Reconfirmar dependencias y rutas antes de aprobar. No modificar estados de 0096 aquí.

## Registro de cambios

- 2026-12-11 — Borrador de preparación solicitado por el propietario; pendiente aprobación de spec. Sin implementación.
