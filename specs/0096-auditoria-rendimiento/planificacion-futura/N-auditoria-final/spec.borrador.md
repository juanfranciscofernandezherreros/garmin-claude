# Spec candidata N — Simplificación y auditoría final de madurez

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Petición y alcance

Consolidar evidencia de los hijos P12–P26 y resultados P8; verificar invariantes backend/frontend de extremo a extremo. Simplificar documentación con una fuente canónica por dato y generación oficial, sin borrar historial ni debilitar gobernanza. Reevaluar arquitectura, pruebas, seguridad, recuperación, UX y rendimiento con evidencia, no con aspiraciones.

Referencias: 0096/P1, 0096/P2, 0096/P9. Dependencias: Bloques aplicables verificados; revisar padres y pendientes residuales, no reimplementar hijos.

## Escenarios de uso y pruebas de aceptación

### Historia 1 — Backend, SQL, caché y cálculos (padre)

Como propietario, quiero resolver P1 con evidencia verificable y sin deteriorar el comportamiento vigente.

**Dado** un entorno sintético y la línea base identificada, **cuando** se realiza el cambio aprobado y su verificación final, **entonces** se satisfacen SC-001 y los invariantes de la spec.

Prueba independiente: equivalencia golden y contratos; comparación 100/500/2500/5000/20000 o límite reproducible; p95 caliente y p50 frío, CPU, RSS y bytes. No marcar P1 hecho hasta completar hijos y alcance restante aprobado.

### Historia 2 — Frontend, carga y renderizados (padre)

Como propietario, quiero resolver P2 con evidencia verificable y sin deteriorar el comportamiento vigente.

**Dado** un entorno sintético y la línea base identificada, **cuando** se realiza el cambio aprobado y su verificación final, **entonces** se satisfacen SC-002 y los invariantes de la spec.

Prueba independiente: navegación, renderizado, filtro, detalle, estados, foco, teclado, consola, scroll y equivalencia; p50/p95 según n; no llamar INP de campo a latencia sintética. Cerrar solo con cobertura total aprobada.

### Historia 3 — Simplificación y auditoría final de madurez

Como propietario, quiero resolver P9 con evidencia verificable y sin deteriorar el comportamiento vigente.

**Dado** un entorno sintético y la línea base identificada, **cuando** se realiza el cambio aprobado y su verificación final, **entonces** se satisfacen SC-003 y los invariantes de la spec.

Prueba independiente: comprobaciones docs/specs/reglas, enlaces y CLI, suites y auditoría independiente del commit; no prometer 10/10 si quedan riesgos o evidencia incompleta.

## Requisitos funcionales

- **FR-001** (P1): DEBE entregar mapa de cambios y comparación global; `ARQUITECTURA.md` y criterios actualizados por cada spec. Ejecutar las unidades P1-A, P1-B, P1-C, P1-D del plan maestro; para una alternativa condicional, justificar decisión con evidencia y aprobación, no fingir implementación.
- **FR-002** (P2): DEBE entregar matriz UI, mapa de datos, resultados de cada hijo. Ejecutar las unidades P2-A, P2-B, P2-C, P2-D del plan maestro; para una alternativa condicional, justificar decisión con evidencia y aprobación, no fingir implementación.
- **FR-003** (P9): DEBE entregar documentación coherente, informe comparativo y registro de pendientes restantes. Ejecutar las unidades P9-A, P9-B, P9-C, P9-D del plan maestro; para una alternativa condicional, justificar decisión con evidencia y aprobación, no fingir implementación.
- **FR-004**: DEBE preservar invariantes, pruebas, privacidad, reproducibilidad y trazabilidad SDD; medir antes/después cuando proceda y registrar limitaciones sin falsear estados.

## Criterios de éxito

- **SC-001** (P1): equivalencia golden y contratos; comparación 100/500/2500/5000/20000 o límite reproducible; p95 caliente y p50 frío, CPU, RSS y bytes. No marcar P1 hecho hasta completar hijos y alcance restante aprobado.
- **SC-002** (P2): navegación, renderizado, filtro, detalle, estados, foco, teclado, consola, scroll y equivalencia; p50/p95 según n; no llamar INP de campo a latencia sintética. Cerrar solo con cobertura total aprobada.
- **SC-003** (P9): comprobaciones docs/specs/reglas, enlaces y CLI, suites y auditoría independiente del commit; no prometer 10/10 si quedan riesgos o evidencia incompleta.
- **SC-004**: las verificaciones finales aplicables quedan registradas con comandos, resultados, evidencias y SHA; handoff validado, auditoría independiente y aprobación antes del cierre. Un criterio obligatorio sin verificar no se declara cumplido.

## Datos, límites y supuestos

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

No se incluyen pendientes de otros bloques salvo coordinación explícita; nuevas necesidades se registran como pendientes de la futura spec. Reconfirmar dependencias y rutas antes de aprobar. No modificar estados de 0096 aquí.

## Registro de cambios

- 2026-12-11 — Borrador de preparación solicitado por el propietario; pendiente aprobación de spec. Sin implementación.
