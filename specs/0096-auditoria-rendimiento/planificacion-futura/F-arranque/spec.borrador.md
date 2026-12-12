# Spec candidata F — Arranque ultrarrápido

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Petición y alcance

Trazar montaje, compilación, servicios, HTTP semántico y primer contenido visible. Aprovechar build válido sin omitir detección de cambio o recuperación de compilación fallida; comprobar puertos antes de iniciar. No cerrar procesos ajenos, no abrir dashboard real; medir con instancia sintética y directorio aislado.

Referencias: 0096/P21. Dependencias: A (P28) y B; valorar efectos de D antes de comparar.

## Escenarios de uso y pruebas de aceptación

### Historia 1 — Arranque ultrarrápido (O10)

Como propietario, quiero resolver P21 con evidencia verificable y sin deteriorar el comportamiento vigente.

**Dado** un entorno sintético y la línea base identificada, **cuando** se realiza el cambio aprobado y su verificación final, **entonces** se satisfacen SC-001 y los invariantes de la spec.

Prueba independiente: reapertura 3,4–3,9 s → meta ≤1,5 s p50; compilación 6,6–6,9 s separada; contenido útil tras arranque meta ≤1,2 s. Mantener resultado funcional y guardas.

## Requisitos funcionales

- **FR-001** (P21): DEBE entregar mejoras lanzador/montaje, pruebas y evidencia por fase. Ejecutar las unidades P21-A, P21-B, P21-C, P21-D del plan maestro; para una alternativa condicional, justificar decisión con evidencia y aprobación, no fingir implementación.
- **FR-002**: DEBE preservar invariantes, pruebas, privacidad, reproducibilidad y trazabilidad SDD; medir antes/después cuando proceda y registrar limitaciones sin falsear estados.

## Criterios de éxito

- **SC-001** (P21): reapertura 3,4–3,9 s → meta ≤1,5 s p50; compilación 6,6–6,9 s separada; contenido útil tras arranque meta ≤1,2 s. Mantener resultado funcional y guardas.
- **SC-002**: las verificaciones finales aplicables quedan registradas con comandos, resultados, evidencias y SHA; handoff validado, auditoría independiente y aprobación antes del cierre. Un criterio obligatorio sin verificar no se declara cumplido.

## Datos, límites y supuestos

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

No se incluyen pendientes de otros bloques salvo coordinación explícita; nuevas necesidades se registran como pendientes de la futura spec. Reconfirmar dependencias y rutas antes de aprobar. No modificar estados de 0096 aquí.

## Registro de cambios

- 2026-12-11 — Borrador de preparación solicitado por el propietario; pendiente aprobación de spec. Sin implementación.
