# Spec candidata M — Diseño y accesibilidad

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Petición y alcance

Auditar diez pestañas con criterios por vista y tema; conservar contenido, flujos y estilo aprobado; diseñar mejoras focalizadas y snapshots deterministas. Verificar semántica, foco, teclado, contraste, estados y layout. Revisión manual real registrada, no inferida de axe; separar cambios visuales de optimización.

Referencias: 0096/P8. Dependencias: G verificado; coordinar P4 y cierre P2.

## Escenarios de uso y pruebas de aceptación

### Historia 1 — Diseño, accesibilidad y regresiones visuales

Como propietario, quiero resolver P8 con evidencia verificable y sin deteriorar el comportamiento vigente.

**Dado** un entorno sintético y la línea base identificada, **cuando** se realiza el cambio aprobado y su verificación final, **entonces** se satisfacen SC-001 y los invariantes de la spec.

Prueba independiente: matriz escritorio/tableta/móvil y temas, Playwright/axe, teclado y revisión manual registrada (no fingirla); no perder contenido ni rendimiento.

## Requisitos funcionales

- **FR-001** (P8): DEBE entregar inventario, cambios UI aprobados, capturas/snapshots sintéticos y criterios por pestaña. Ejecutar las unidades P8-A, P8-B, P8-C, P8-D del plan maestro; para una alternativa condicional, justificar decisión con evidencia y aprobación, no fingir implementación.
- **FR-002**: DEBE preservar invariantes, pruebas, privacidad, reproducibilidad y trazabilidad SDD; medir antes/después cuando proceda y registrar limitaciones sin falsear estados.

## Criterios de éxito

- **SC-001** (P8): matriz escritorio/tableta/móvil y temas, Playwright/axe, teclado y revisión manual registrada (no fingirla); no perder contenido ni rendimiento.
- **SC-002**: las verificaciones finales aplicables quedan registradas con comandos, resultados, evidencias y SHA; handoff validado, auditoría independiente y aprobación antes del cierre. Un criterio obligatorio sin verificar no se declara cumplido.

## Datos, límites y supuestos

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

No se incluyen pendientes de otros bloques salvo coordinación explícita; nuevas necesidades se registran como pendientes de la futura spec. Reconfirmar dependencias y rutas antes de aprobar. No modificar estados de 0096 aquí.

## Registro de cambios

- 2026-12-11 — Borrador de preparación solicitado por el propietario; pendiente aprobación de spec. Sin implementación.
