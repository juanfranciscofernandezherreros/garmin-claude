# Plan candidato K — Seguridad y privacidad

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Entrada y dependencias

0096/P5. Coordinar B/D/L; revisar invariantes de seguridad al inicio aunque el cierre sea posterior.

## Diseño técnico

Modelo de amenazas de aplicación local; revisar loopback, Host/Origin, límites de cuerpo antes de acumulación, controles de sesión/CSRF según arquitectura, errores sanitizados, dependencias y roles PostgreSQL. Mantener mínimo privilegio y separar migración/ejecución. No convertir X-Notas en falsa autenticación ni exponer a red; no usar secretos reales. Dependencias o cambios de acceso requieren aprobación.

### P5 — Seguridad y privacidad

**Dependencias:** coordinar P12/P17/P6; análisis de amenazas antes de cambios de seguridad.

- P5-A: Revisar amenazas del producto local: bind loopback, Host/Origin/CORS, cabeceras, peticiones locales, límites de cuerpo y tratamiento de errores. No asumir que una cabecera fija es autenticación; no habilitar acceso remoto.
- P5-B: Revisar dependencias Python/Node y vulnerabilidades con herramientas aprobadas, fijación de versiones, permisos de CI y secretos; priorizar por explotabilidad y alcance, no actualizaciones indiscriminadas.
- P5-C: Revisar roles y privilegios PostgreSQL, RLS y filtrado por usuario; probar aislamiento entre usuarios inventados, conexiones reutilizadas y writes parametrizados. Diseñar cambios de roles/migraciones solo con aprobación y sin perder recuperación.
- P5-D: Reforzar validación runtime de esquemas Pydantic críticos y límites de cuerpo antes de acumular memoria si viable; redactar errores y logs, probar ausencia de secretos y preservar contrato salvo revisión aprobada.

Entregable: amenazas, matriz de riesgos, remediaciones y excepciones justificadas.

Verificación de aceptación: pruebas locales negativas Host/Origin, payload grande y errores, permisos y aislamiento, dependencias y logs sintéticos; no acceder a cuenta Garmin ni secretos del usuario.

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

Pruebas negativas Host/Origin, payload excesivo, errores, permisos, transacciones y datos entre usuarios sintéticos; auditoría de dependencias verificable y excepciones justificadas; no afirmar cobertura de producción sin evidencia.

Reutilizar la metodología corregida por A: commit completo, huella de medidor/fixtures, condiciones equivalentes, seed y fecha, n, p50/p95 cuando suficiente, p99 solo n≥200, separar perfiles y ruido; registrar límites de 20.000. Sin metas absolutas de CI sensibles al hardware. No ejecutar suites de aceptación tras cada tarea: escribir pruebas en la fase de implementación y ejecutarlas al final del bloque aprobado. Precondiciones de seguridad, hooks y mediciones diagnósticas necesarias no se aplazan. La batería común V01–V10 está en ../../plan-ejecucion-backlog.md.

## Entrega

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Actualizar arquitectura, changelog, criterios, fuentes y documentación generada; registrar resultados reales, tareas y pendientes origen; handoff real con receptor Codex, SHA exacto y verificación de transferencia. La auditoría y aprobación final son posteriores.

## Aprobación

Pendiente: no autoriza implementación. Tras aprobar spec, revisar y ejecutar la fase local de plan/tareas/analyze según Spec Kit.
