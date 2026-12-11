# Spec candidata A — Infraestructura de medición fiable

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Petición y alcance

Reutilizar el harness de 0096; recuperar el helper de navegador vigente sin duplicarlo, definir identidad reproducible del medidor y separar el build frío del artefacto local. La procedencia se fija antes de medir. Usar clúster/puertos/perfiles temporales propios. No modificar evidencias históricas ni reabrir A-001/A-002 como si fueran nuevas incidencias.

Referencias: 0096/P10, 0096/P27, 0096/P28. Dependencias: 0096 incorporada o referencia disponible mediante proceso autorizado. P4/P7 quedan abiertos.

## Escenarios de uso y pruebas de aceptación

### Historia 1 — Reparar benchmark histórico

Como propietario, quiero resolver P10 con evidencia verificable y sin deteriorar el comportamiento vigente.

**Dado** un entorno sintético y la línea base identificada, **cuando** se realiza el cambio aprobado y su verificación final, **entonces** se satisfacen SC-001 y los invariantes de la spec.

Prueba independiente: ejecución histórica con fixtures, JSON válido, cero errores no previstos, código de salida correcto y sin red real; registrar no comparabilidad si existe.

### Historia 2 — Procedencia reproducible de mediciones

Como propietario, quiero resolver P27 con evidencia verificable y sin deteriorar el comportamiento vigente.

**Dado** un entorno sintético y la línea base identificada, **cuando** se realiza el cambio aprobado y su verificación final, **entonces** se satisfacen SC-002 y los invariantes de la spec.

Prueba independiente: reconstruir código de medición de una ejecución nueva y repetir selección; no reescribir ni certificar retroactivamente evidencias 0096 con A-002.

### Historia 3 — Aislar compilación en frío

Como propietario, quiero resolver P28 con evidencia verificable y sin deteriorar el comportamiento vigente.

**Dado** un entorno sintético y la línea base identificada, **cuando** se realiza el cambio aprobado y su verificación final, **entonces** se satisfacen SC-003 y los invariantes de la spec.

Prueba independiente: hashes de artefactos preexistentes idénticos antes/después en copia de prueba, ausencia de temporales propios tras fallo, medición reproducible; no alterar A-001 histórico.

## Requisitos funcionales

- **FR-001** (P10): DEBE entregar benchmark reparado, pruebas y guía. Ejecutar las unidades P10-A, P10-B, P10-C, P10-D del plan maestro; para una alternativa condicional, justificar decisión con evidencia y aprobación, no fingir implementación.
- **FR-002** (P27): DEBE entregar metadatos verificables, tests, guía y evidencias nuevas identificables. Ejecutar las unidades P27-A, P27-B, P27-C, P27-D del plan maestro; para una alternativa condicional, justificar decisión con evidencia y aprobación, no fingir implementación.
- **FR-003** (P28): DEBE entregar compilación aislada, tests y guía. Ejecutar las unidades P28-A, P28-B, P28-C, P28-D del plan maestro; para una alternativa condicional, justificar decisión con evidencia y aprobación, no fingir implementación.
- **FR-004**: DEBE preservar invariantes, pruebas, privacidad, reproducibilidad y trazabilidad SDD; medir antes/después cuando proceda y registrar limitaciones sin falsear estados.

## Criterios de éxito

- **SC-001** (P10): ejecución histórica con fixtures, JSON válido, cero errores no previstos, código de salida correcto y sin red real; registrar no comparabilidad si existe.
- **SC-002** (P27): reconstruir código de medición de una ejecución nueva y repetir selección; no reescribir ni certificar retroactivamente evidencias 0096 con A-002.
- **SC-003** (P28): hashes de artefactos preexistentes idénticos antes/después en copia de prueba, ausencia de temporales propios tras fallo, medición reproducible; no alterar A-001 histórico.
- **SC-004**: las verificaciones finales aplicables quedan registradas con comandos, resultados, evidencias y SHA; handoff validado, auditoría independiente y aprobación antes del cierre. Un criterio obligatorio sin verificar no se declara cumplido.

## Datos, límites y supuestos

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

No se incluyen pendientes de otros bloques salvo coordinación explícita; nuevas necesidades se registran como pendientes de la futura spec. Reconfirmar dependencias y rutas antes de aprobar. No modificar estados de 0096 aquí.

## Registro de cambios

- 2026-12-11 — Borrador de preparación solicitado por el propietario; pendiente aprobación de spec. Sin implementación.
