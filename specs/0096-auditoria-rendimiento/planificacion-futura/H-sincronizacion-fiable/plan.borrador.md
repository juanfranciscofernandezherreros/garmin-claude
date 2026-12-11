# Plan candidato H — Sincronización fiable

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Entrada y dependencias

0096/P11. 0096 disponible; independiente de las optimizaciones, puede adelantarse.

## Diseño técnico

Seguir el error de listado desde CLI hasta servicio/router/UI y distinguir resultado parcial, fallo y éxito real conforme al contrato aprobado. No alterar pausas ni reintentos sin autorización. Mantener idempotencia y proteger registros de credenciales; simular Garmin antes de importar módulos. Verificar que cualquier nuevo mensaje de error es sanitizado y accionable.

### P11 — Sincronización informa éxito falso

**Dependencias:** H, independiente de optimización. **Rutas:** `backend/app/cli/garmin_sync.py`, `backend/app/services/sync_service.py`, router sync y consumidores UI (confirmar).

- P11-A: Revisar cadena de error de lista de actividades, código de salida, servicio y UI, y otros fallos parciales. Definir semántica aprobada de éxito/fallo/parcial y datos conservados.
- P11-B: Propagar fallo de lista al resultado observable sin ocultar errores; no modificar reintentos, pausas ni política de Garmin fuera del alcance aprobado.
- P11-C: Alinear API y mensaje de UI si el contrato aprobado lo requiere; preservar escrituras parciales seguras, idempotencia y ausencia de credenciales en mensajes.
- P11-D: Escribir pruebas con GarminFalso de éxito, lista fallida, timeout, detalle parcial, ejecución siguiente y concurrencia; preparar comprobación HTTP sintética de POST /sync.

Entregable: corrección trazable y pruebas, contrato/docs si cambia con aprobación.

Verificación de aceptación: una lista fallida no se declara éxito total; recuperación e idempotencia, pausas sin cambios, API/UI coherentes, cero acceso Garmin real.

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

Garmin falso: listado fallido no indica éxito total; detalle parcial, recuperación posterior, repetición, timeout y concurrencia. Cero llamadas reales; estado API/UI coherente; pruebas de contrato y golden aplicables.

Reutilizar la metodología corregida por A: commit completo, huella de medidor/fixtures, condiciones equivalentes, seed y fecha, n, p50/p95 cuando suficiente, p99 solo n≥200, separar perfiles y ruido; registrar límites de 20.000. Sin metas absolutas de CI sensibles al hardware. No ejecutar suites de aceptación tras cada tarea: escribir pruebas en la fase de implementación y ejecutarlas al final del bloque aprobado. Precondiciones de seguridad, hooks y mediciones diagnósticas necesarias no se aplazan. La batería común V01–V10 está en ../../plan-ejecucion-backlog.md.

## Entrega

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Actualizar arquitectura, changelog, criterios, fuentes y documentación generada; registrar resultados reales, tareas y pendientes origen; handoff real con receptor Codex, SHA exacto y verificación de transferencia. La auditoría y aprobación final son posteriores.

## Aprobación

Pendiente: no autoriza implementación. Tras aprobar spec, revisar y ejecutar la fase local de plan/tareas/analyze según Spec Kit.
