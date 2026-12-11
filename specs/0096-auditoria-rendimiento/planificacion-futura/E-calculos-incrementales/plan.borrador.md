# Plan candidato E — Cálculos incrementales

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Entrada y dependencias

0096/P20. C/D verificados; mapa de dependencias y reglas de invalidación revisados.

## Diseño técnico

Construir matriz de cambio → entradas → vistas/cálculos afectados. Evaluar versionado por dependencias y recomposición parcial; conservar camino de reconstrucción completa como referencia de equivalencia y recuperación. No guardar datos derivados sin política de consistencia. Cubrir fecha, plan, notas, peso, comidas, sincronización y peticiones simultáneas.

### P20 — Cálculos incrementales (O09)

**Dependencias:** P15/P17 y mapa de dependencias aprobado. **Rutas:** servicios de dashboard/vistas y caché, dominio.

- P20-A: Mapear cada vista y cálculo a entradas de actividad, diarios, peso, notas, comidas, plan, fecha y código; medir alcance de invalidaciones y dependencias transitivas.
- P20-B: Diseñar invalidación por dependencia/versión con reconstrucción total como referencia, política ante cambios múltiples y concurrencia; evitar fragmentación de estado y datos obsoletos.
- P20-C: Implementar recomposición selectiva solo en casos aprobados, conservar exactitud, límites de memoria y fallback correcto; registrar escenarios que requieren reconstrucción completa.
- P20-D: Escribir comparación incremental vs total para mutaciones, fecha, borrado, vacíos, concurrencia y plan; preparar métrica de vistas recompuestas y tiempos.

Entregable: mapa, código, tests de equivalencia.

Verificación de aceptación: referencia composición 726 ms con 500; meta tentativa ≤250 ms para escenario equivalente, distinguir actualización parcial de reconstrucción; no presentar menor trabajo como aceleración de cálculo completo.

## Decisiones, riesgos y alternativas

Confirmar rutas propuestas contra el árbol vigente. Separar hipótesis de decisiones aprobadas. Si una mejora es condicional, medir la causa antes de modificar; si el beneficio no se confirma, proponer descarte y obtener decisión. Evitar nuevas dependencias, cambios de contrato y migraciones no aprobadas. Usar las tareas de preparación para fijar entradas, salidas, errores, compatibilidad y mecanismo de reversión no destructivo. Mantener el comportamiento vigente como referencia.

## Comprobación de la constitución (preliminar)

| Principio | Diseño / condición a verificar |
|---|---|
| I. Media maratón | Conservar resultados, fechas, plan y precisión deportiva. |
| II. Privacidad | Solo datos sintéticos, guardas fail-closed y evidencias sanitizadas. |
| III. Decide el usuario | Aprobaciones pendientes; objetivos y decisiones de alcance sujetos al propietario. |
| IV. Español | Documentos, tareas y commits en español. |
| V. Un solo sitio por dato | No crear fuentes alternativas sin decisión; mantener coherencia. |
| VI. Una interfaz conectada | Conservar interfaz vigente y contratos aprobados. |
| VII. Verificado y documentado | Batería final por spec, evidencia y documentación oficial. |
| VIII. Git | Nueva rama mediante Spec Kit, hooks, commits, sin integración no autorizada. |
| IX. Colaboración | Codex planifica/audita; Claude implementa y entrega handoff. |

## Verificación y metodología

Comparar incremental frente a reconstrucción íntegra, golden y concurrencia. 726 ms composición con 500 → meta tentativa ≤250 ms para trabajo equivalente; informar por separado ahorro de trabajo y aceleración. Sin valores obsoletos.

Reutilizar la metodología corregida por A: commit completo, huella de medidor/fixtures, condiciones equivalentes, seed y fecha, n, p50/p95 cuando suficiente, p99 solo n≥200, separar perfiles y ruido; registrar límites de 20.000. Sin metas absolutas de CI sensibles al hardware. No ejecutar suites de aceptación tras cada tarea: escribir pruebas en la fase de implementación y ejecutarlas al final del bloque aprobado. Precondiciones de seguridad, hooks y mediciones diagnósticas necesarias no se aplazan. La batería común V01–V10 está en ../../plan-ejecucion-backlog.md.

## Entrega

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Actualizar arquitectura, changelog, criterios, fuentes y documentación generada; registrar resultados reales, tareas y pendientes origen; handoff real con receptor Codex, SHA exacto y verificación de transferencia. La auditoría y aprobación final son posteriores.

## Aprobación

Pendiente: no autoriza implementación. Tras aprobar spec, revisar y ejecutar la fase local de plan/tareas/analyze según Spec Kit.
