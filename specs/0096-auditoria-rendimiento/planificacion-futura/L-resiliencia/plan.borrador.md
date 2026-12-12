# Plan candidato L — Backups, restauración y migraciones

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Entrada y dependencias

0096/P6. Coordinar K y cambios de esquema autorizados.

## Diseño técnico

Diseñar backup local con política de protección y retención, restaurar a instancia distinta, validar integridad y permisos. Inventariar versiones y migraciones, automatizar orden/idempotencia con rollback o recuperación documentada; excluir destructivas por defecto. Medir RPO/RTO en ensayo, no ejecutar sobre base real sin autorización independiente.

### P6 — Resiliencia, backups y migraciones

**Dependencias:** P5 para roles; sin usar base real sin autorización separada. **Rutas:** `backend/db/`, repositorios y CLI, documentación de instalación/operación.

- P6-A: Inventariar esquema, migraciones, estrategia existente y dependencias; establecer RPO/RTO y almacenamiento de copias como propuestas del propietario; identificar migraciones destructivas y prerequisitos.
- P6-B: Diseñar backup/restauración local explícitos, validación de integridad, protección de datos y retención; probar solo clúster efímero con credenciales inventadas. No versionar dumps ni incluirlos en servicios externos.
- P6-C: Diseñar registro/orden de migraciones, preflight, transacciones y rollback o restauración según tipo; validar idempotencia donde aplique y detectar versión incompatible. No ejecutar migraciones destructivas reales.
- P6-D: Preparar recuperación de caída de API/BD, mensajes útiles, runbook, tiempos de restauración y chequeos post-restauración; coordinar sync P11 sin ocultar fallos.

Entregable: procedimiento reproducible y herramientas locales aprobadas, manifiesto sin datos, informe de recuperación.

Verificación de aceptación: backup de fixture → restaurar en otra instancia → recuentos/checksums → operación API, migración desde versiones sintéticas admitidas, fallo simulado y recuperación. RPO/RTO medidos solo en entorno de prueba.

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

Backup de fixture → restaurar en otra instancia → checksums, recuentos y API; migrar versiones soportadas, fallo simulado y recuperación. Sin datos reales, sin volcar datos privados, limpieza de temporales.

Reutilizar la metodología corregida por A: commit completo, huella de medidor/fixtures, condiciones equivalentes, seed y fecha, n, p50/p95 cuando suficiente, p99 solo n≥200, separar perfiles y ruido; registrar límites de 20.000. Sin metas absolutas de CI sensibles al hardware. No ejecutar suites de aceptación tras cada tarea: escribir pruebas en la fase de implementación y ejecutarlas al final del bloque aprobado. Precondiciones de seguridad, hooks y mediciones diagnósticas necesarias no se aplazan. La batería común V01–V10 está en ../../plan-ejecucion-backlog.md.

## Entrega

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Actualizar arquitectura, changelog, criterios, fuentes y documentación generada; registrar resultados reales, tareas y pendientes origen; handoff real con receptor Codex, SHA exacto y verificación de transferencia. La auditoría y aprobación final son posteriores.

## Aprobación

Pendiente: no autoriza implementación. Tras aprobar spec, revisar y ejecutar la fase local de plan/tareas/analyze según Spec Kit.
