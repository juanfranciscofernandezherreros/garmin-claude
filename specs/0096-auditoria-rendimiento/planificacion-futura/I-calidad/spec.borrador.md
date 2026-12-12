# Spec candidata I — Calidad, modularidad y tipado

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Petición y alcance

Extraer validación de plan al dominio sin dependencia inversa de comprobar.py; preservar CLI y códigos. Descomponer comprobaciones por responsabilidad conservando fachada. Sustituir redirect_stdout global si se confirma conflicto concurrente; fortalecer AST de imports/ciclos. Introducir lint/tipos gradualmente con aprobación de dependencias.

Referencias: 0096/P3. Dependencias: Cambios estructurales estabilizados, en especial C/D/E.

## Escenarios de uso y pruebas de aceptación

### Historia 1 — Calidad, tipado y modularidad

Como propietario, quiero resolver P3 con evidencia verificable y sin deteriorar el comportamiento vigente.

**Dado** un entorno sintético y la línea base identificada, **cuando** se realiza el cambio aprobado y su verificación final, **entonces** se satisfacen SC-001 y los invariantes de la spec.

Prueba independiente: pruebas golden/contratos/CLI y arquitectura; test concurrente del logging; lint/tipos acordados, sin degradación de latencia ni cambios de comportamiento. No perseguir métricas de líneas por sí mismas.

## Requisitos funcionales

- **FR-001** (P3): DEBE entregar módulos cohesionados, tests de arquitectura y equivalencia, CLI intacta. Ejecutar las unidades P3-A, P3-B, P3-C, P3-D del plan maestro; para una alternativa condicional, justificar decisión con evidencia y aprobación, no fingir implementación.
- **FR-002**: DEBE preservar invariantes, pruebas, privacidad, reproducibilidad y trazabilidad SDD; medir antes/después cuando proceda y registrar limitaciones sin falsear estados.

## Criterios de éxito

- **SC-001** (P3): pruebas golden/contratos/CLI y arquitectura; test concurrente del logging; lint/tipos acordados, sin degradación de latencia ni cambios de comportamiento. No perseguir métricas de líneas por sí mismas.
- **SC-002**: las verificaciones finales aplicables quedan registradas con comandos, resultados, evidencias y SHA; handoff validado, auditoría independiente y aprobación antes del cierre. Un criterio obligatorio sin verificar no se declara cumplido.

## Datos, límites y supuestos

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

No se incluyen pendientes de otros bloques salvo coordinación explícita; nuevas necesidades se registran como pendientes de la futura spec. Reconfirmar dependencias y rutas antes de aprobar. No modificar estados de 0096 aquí.

## Registro de cambios

- 2026-12-11 — Borrador de preparación solicitado por el propietario; pendiente aprobación de spec. Sin implementación.
