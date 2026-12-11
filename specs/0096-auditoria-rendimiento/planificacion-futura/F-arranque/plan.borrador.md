# Plan candidato F — Arranque ultrarrápido

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Entrada y dependencias

0096/P21. A (P28) y B; valorar efectos de D antes de comparar.

## Diseño técnico

Trazar montaje, compilación, servicios, HTTP semántico y primer contenido visible. Aprovechar build válido sin omitir detección de cambio o recuperación de compilación fallida; comprobar puertos antes de iniciar. No cerrar procesos ajenos, no abrir dashboard real; medir con instancia sintética y directorio aislado.

### P21 — Arranque ultrarrápido (O10)

**Dependencias:** P28 para benchmark frío; coordinar B/D. **Rutas:** `backend/app/cli/servidor_local.py`, `frontend/montaje.py`, lanzadores.

- P21-A: Separar instalación, build, copia/montaje, servicios, readiness, primer dashboard y contenido visible; inventariar huellas y validez de recursos.
- P21-B: Reutilizar build válido, evitar montajes innecesarios y optimizar arranque de procesos solo cuando sea seguro; preservar detección de cambios de código y versión.
- P21-C: Diseñar fallo de compilación seguro, no servir build obsoleto como nuevo, no cerrar procesos ajenos ni reutilizar puertos ocupados sin comprobación.
- P21-D: Escribir pruebas de build válido/obsoleto/fallido, arranque/reapertura, puertos y cierre; preparar benchmark en entorno propio.

Entregable: mejoras lanzador/montaje, pruebas y evidencia por fase.

Verificación de aceptación: reapertura 3,4–3,9 s → meta ≤1,5 s p50; compilación 6,6–6,9 s separada; contenido útil tras arranque meta ≤1,2 s. Mantener resultado funcional y guardas.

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

Reapertura 3,4–3,9 s → meta p50 ≤1,5 s; contenido útil ≤1,2 s tentativa; compilación 6,6–6,9 s separada. Repetir frío/caliente, error, cambio de código, puertos ocupados y limpieza.

Reutilizar la metodología corregida por A: commit completo, huella de medidor/fixtures, condiciones equivalentes, seed y fecha, n, p50/p95 cuando suficiente, p99 solo n≥200, separar perfiles y ruido; registrar límites de 20.000. Sin metas absolutas de CI sensibles al hardware. No ejecutar suites de aceptación tras cada tarea: escribir pruebas en la fase de implementación y ejecutarlas al final del bloque aprobado. Precondiciones de seguridad, hooks y mediciones diagnósticas necesarias no se aplazan. La batería común V01–V10 está en ../../plan-ejecucion-backlog.md.

## Entrega

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Actualizar arquitectura, changelog, criterios, fuentes y documentación generada; registrar resultados reales, tareas y pendientes origen; handoff real con receptor Codex, SHA exacto y verificación de transferencia. La auditoría y aprobación final son posteriores.

## Aprobación

Pendiente: no autoriza implementación. Tras aprobar spec, revisar y ejecutar la fase local de plan/tareas/analyze según Spec Kit.
