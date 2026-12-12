# Spec candidata B — Conexiones PostgreSQL y caché

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Petición y alcance

Diseñar adquisición y devolución de conexiones acotadas por ciclo de vida de API y transacción; rollback ante fallo y descarte de conexiones inválidas. Mantener el modo CLI vigente si conviene. Revisar escaneo de código: snapshot con caducidad o mecanismo equivalente con semántica explícita, sin perder aviso de reinicio. Medir P12/P13 por separado cuando sea posible; P14 solo tras perfil residual, no incorporar un nuevo mecanismo de invalidación sin demostrar ventaja.

Referencias: 0096/P12, 0096/P13, 0096/P14. Dependencias: A verificada; preservar invariantes de P5, aunque su bloque se cierre después.

## Escenarios de uso y pruebas de aceptación

### Historia 1 — Reutilización de conexiones PostgreSQL (O01)

Como propietario, quiero resolver P12 con evidencia verificable y sin deteriorar el comportamiento vigente.

**Dado** un entorno sintético y la línea base identificada, **cuando** se realiza el cambio aprobado y su verificación final, **entonces** se satisfacen SC-001 y los invariantes de la spec.

Prueba independiente: API caliente p95 frente a 228 ms, conexión antes 80–100 ms; objetivo conjunto P12/P13 ≤60 ms p95 (tentativo), no adjudicar todo a P12; 304, invalidación, concurrencia, aislamiento, fallos y sin fuga de recursos.

### Historia 2 — Evitar escaneo de código por petición (O02)

Como propietario, quiero resolver P13 con evidencia verificable y sin deteriorar el comportamiento vigente.

**Dado** un entorno sintético y la línea base identificada, **cuando** se realiza el cambio aprobado y su verificación final, **entonces** se satisfacen SC-002 y los invariantes de la spec.

Prueba independiente: reducir coste de 35–45 ms por petición sin perder detección acordada; comparar p50/p95/304 junto con P12 y conservar contenido.

### Historia 3 — Comprobación eficiente de cambios (O03)

Como propietario, quiero resolver P14 con evidencia verificable y sin deteriorar el comportamiento vigente.

**Dado** un entorno sintético y la línea base identificada, **cuando** se realiza el cambio aprobado y su verificación final, **entonces** se satisfacen SC-003 y los invariantes de la spec.

Prueba independiente: huella correcta y reducción demostrada sin perder invalidaciones; si no compensa, registrar descarte motivado aprobado, no marcar como optimización implementada.

## Requisitos funcionales

- **FR-001** (P12): DEBE entregar gestor y configuración acotados, tests, métricas y docs. Ejecutar las unidades P12-A, P12-B, P12-C, P12-D del plan maestro; para una alternativa condicional, justificar decisión con evidencia y aprobación, no fingir implementación.
- **FR-002** (P13): DEBE entregar implementación y pruebas, métrica de escaneo y aviso. Ejecutar las unidades P13-A, P13-B, P13-C, P13-D del plan maestro; para una alternativa condicional, justificar decisión con evidencia y aprobación, no fingir implementación.
- **FR-003** (P14): DEBE entregar estudio residual, decisión aprobada y código/tests solo si justificado. Ejecutar las unidades P14-A, P14-B, P14-C, P14-D del plan maestro; para una alternativa condicional, justificar decisión con evidencia y aprobación, no fingir implementación.
- **FR-004**: DEBE preservar invariantes, pruebas, privacidad, reproducibilidad y trazabilidad SDD; medir antes/después cuando proceda y registrar limitaciones sin falsear estados.

## Criterios de éxito

- **SC-001** (P12): API caliente p95 frente a 228 ms, conexión antes 80–100 ms; objetivo conjunto P12/P13 ≤60 ms p95 (tentativo), no adjudicar todo a P12; 304, invalidación, concurrencia, aislamiento, fallos y sin fuga de recursos.
- **SC-002** (P13): reducir coste de 35–45 ms por petición sin perder detección acordada; comparar p50/p95/304 junto con P12 y conservar contenido.
- **SC-003** (P14): huella correcta y reducción demostrada sin perder invalidaciones; si no compensa, registrar descarte motivado aprobado, no marcar como optimización implementada.
- **SC-004**: las verificaciones finales aplicables quedan registradas con comandos, resultados, evidencias y SHA; handoff validado, auditoría independiente y aprobación antes del cierre. Un criterio obligatorio sin verificar no se declara cumplido.

## Datos, límites y supuestos

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

No se incluyen pendientes de otros bloques salvo coordinación explícita; nuevas necesidades se registran como pendientes de la futura spec. Reconfirmar dependencias y rutas antes de aprobar. No modificar estados de 0096 aquí.

## Registro de cambios

- 2026-12-11 — Borrador de preparación solicitado por el propietario; pendiente aprobación de spec. Sin implementación.
