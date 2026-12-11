# Spec candidata C — Lectura eficiente del histórico y JSON

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Petición y alcance

Inventariar campos usados por cada cálculo y distinguir proyección/resumen/detalle. Mantener snapshot consistente y orden. Separar recuperación selectiva de detalle con repositorio dedicado, evitando N+1. Reutilizar conversiones solo con identidad/versionado correcto; mantener equivalencia de números, fechas y plan. Si cambia un contrato público, detener esa parte hasta aprobación explícita en la spec correspondiente.

Referencias: 0096/P15, 0096/P16, 0096/P19. Dependencias: B verificada; acordar interfaz de detalle con D sin depender de un contrato aún inexistente.

## Escenarios de uso y pruebas de aceptación

### Historia 1 — Lectura eficiente del histórico (O04)

Como propietario, quiero resolver P15 con evidencia verificable y sin deteriorar el comportamiento vigente.

**Dado** un entorno sintético y la línea base identificada, **cuando** se realiza el cambio aprobado y su verificación final, **entonces** se satisfacen SC-001 y los invariantes de la spec.

Prueba independiente: leer_todo 680 ms de referencia y reconstrucción 1–1,4 s; meta conjunta P15/P16/P19 p50 ≤600 ms con 500; reducir memoria y bytes sin cambiar cálculos, reportar p95 cuando n suficiente.

### Historia 2 — Detalles de actividad bajo demanda (O05)

Como propietario, quiero resolver P16 con evidencia verificable y sin deteriorar el comportamiento vigente.

**Dado** un entorno sintético y la línea base identificada, **cuando** se realiza el cambio aprobado y su verificación final, **entonces** se satisfacen SC-002 y los invariantes de la spec.

Prueba independiente: equivalencia de detalle y cálculos, descarga inicial reducida y latencia de detalle no degradada; no desplazar coste a una cascada de peticiones.

### Historia 3 — Conversiones y serialización JSON (O08)

Como propietario, quiero resolver P19 con evidencia verificable y sin deteriorar el comportamiento vigente.

**Dado** un entorno sintético y la línea base identificada, **cuando** se realiza el cambio aprobado y su verificación final, **entonces** se satisfacen SC-003 y los invariantes de la spec.

Prueba independiente: reducción demostrada frente a perfil leer_todo/serializar_dashboard, sin pérdida de precisión o contrato; objetivo combinado P15–P19, no sumar ganancias solapadas.

## Requisitos funcionales

- **FR-001** (P15): DEBE entregar repositorio/servicios optimizados, mapa de campos y golden tests. Ejecutar las unidades P15-A, P15-B, P15-C, P15-D del plan maestro; para una alternativa condicional, justificar decisión con evidencia y aprobación, no fingir implementación.
- **FR-002** (P16): DEBE entregar acceso selectivo, cliente y tests de contrato si corresponde. Ejecutar las unidades P16-A, P16-B, P16-C, P16-D del plan maestro; para una alternativa condicional, justificar decisión con evidencia y aprobación, no fingir implementación.
- **FR-003** (P19): DEBE entregar cambios selectivos, pruebas y perfil comparativo. Ejecutar las unidades P19-A, P19-B, P19-C, P19-D del plan maestro; para una alternativa condicional, justificar decisión con evidencia y aprobación, no fingir implementación.
- **FR-004**: DEBE preservar invariantes, pruebas, privacidad, reproducibilidad y trazabilidad SDD; medir antes/después cuando proceda y registrar limitaciones sin falsear estados.

## Criterios de éxito

- **SC-001** (P15): leer_todo 680 ms de referencia y reconstrucción 1–1,4 s; meta conjunta P15/P16/P19 p50 ≤600 ms con 500; reducir memoria y bytes sin cambiar cálculos, reportar p95 cuando n suficiente.
- **SC-002** (P16): equivalencia de detalle y cálculos, descarga inicial reducida y latencia de detalle no degradada; no desplazar coste a una cascada de peticiones.
- **SC-003** (P19): reducción demostrada frente a perfil leer_todo/serializar_dashboard, sin pérdida de precisión o contrato; objetivo combinado P15–P19, no sumar ganancias solapadas.
- **SC-004**: las verificaciones finales aplicables quedan registradas con comandos, resultados, evidencias y SHA; handoff validado, auditoría independiente y aprobación antes del cierre. Un criterio obligatorio sin verificar no se declara cumplido.

## Datos, límites y supuestos

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

No se incluyen pendientes de otros bloques salvo coordinación explícita; nuevas necesidades se registran como pendientes de la futura spec. Reconfirmar dependencias y rutas antes de aprobar. No modificar estados de 0096 aquí.

## Registro de cambios

- 2026-12-11 — Borrador de preparación solicitado por el propietario; pendiente aprobación de spec. Sin implementación.
