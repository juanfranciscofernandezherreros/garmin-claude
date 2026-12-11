# Spec candidata J — Eficacia de pruebas y CI

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Petición y alcance

Inventariar pruebas y cobertura de ramas; priorizar módulos críticos y propiedades. Añadir contratos runtime y casos negativos, evaluar mutación con presupuesto. Definir checks deterministas de consultas, conexiones, bytes y esquema; evitar umbrales de reloj inestables. Proponer workflow estable y required checks, verificar configuración de GitHub sin asumir permisos.

Referencias: 0096/P4, 0096/P7. Dependencias: A y cambios relevantes; coordinar controles con cada spec; configuración remota exige permiso específico.

## Escenarios de uso y pruebas de aceptación

### Historia 1 — Eficacia de pruebas

Como propietario, quiero resolver P4 con evidencia verificable y sin deteriorar el comportamiento vigente.

**Dado** un entorno sintético y la línea base identificada, **cuando** se realiza el cambio aprobado y su verificación final, **entonces** se satisfacen SC-001 y los invariantes de la spec.

Prueba independiente: suite completa, cobertura inicial/final comparable, propiedades reproducibles, mutantes explicados y defectos representativos detectados; documentar exclusiones y tiempos.

### Historia 2 — CI y prevención de regresiones

Como propietario, quiero resolver P7 con evidencia verificable y sin deteriorar el comportamiento vigente.

**Dado** un entorno sintético y la línea base identificada, **cuando** se realiza el cambio aprobado y su verificación final, **entonces** se satisfacen SC-002 y los invariantes de la spec.

Prueba independiente: PR de prueba autorizada/ejecución CI, casos de regresión deliberada detectados en fixtures y ejecución normal en verde; confirmar que el check obligatorio funciona. No afirmar CI requerida sin prueba de configuración.

## Requisitos funcionales

- **FR-001** (P4): DEBE entregar informe de cobertura/eficacia, tests y estrategia de regresión; incorporar P10/P27/P28 según sus fichas. Ejecutar las unidades P4-A, P4-B, P4-C, P4-D del plan maestro; para una alternativa condicional, justificar decisión con evidencia y aprobación, no fingir implementación.
- **FR-002** (P7): DEBE entregar workflow y política de CI aprobados, checks y documentación, evidencia de configuración si autorizada. Ejecutar las unidades P7-A, P7-B, P7-C, P7-D del plan maestro; para una alternativa condicional, justificar decisión con evidencia y aprobación, no fingir implementación.
- **FR-003**: DEBE preservar invariantes, pruebas, privacidad, reproducibilidad y trazabilidad SDD; medir antes/después cuando proceda y registrar limitaciones sin falsear estados.

## Criterios de éxito

- **SC-001** (P4): suite completa, cobertura inicial/final comparable, propiedades reproducibles, mutantes explicados y defectos representativos detectados; documentar exclusiones y tiempos.
- **SC-002** (P7): PR de prueba autorizada/ejecución CI, casos de regresión deliberada detectados en fixtures y ejecución normal en verde; confirmar que el check obligatorio funciona. No afirmar CI requerida sin prueba de configuración.
- **SC-003**: las verificaciones finales aplicables quedan registradas con comandos, resultados, evidencias y SHA; handoff validado, auditoría independiente y aprobación antes del cierre. Un criterio obligatorio sin verificar no se declara cumplido.

## Datos, límites y supuestos

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

No se incluyen pendientes de otros bloques salvo coordinación explícita; nuevas necesidades se registran como pendientes de la futura spec. Reconfirmar dependencias y rutas antes de aprobar. No modificar estados de 0096 aquí.

## Registro de cambios

- 2026-12-11 — Borrador de preparación solicitado por el propietario; pendiente aprobación de spec. Sin implementación.
