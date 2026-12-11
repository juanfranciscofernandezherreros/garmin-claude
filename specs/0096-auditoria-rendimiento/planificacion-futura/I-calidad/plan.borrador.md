# Plan candidato I — Calidad, modularidad y tipado

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Entrada y dependencias

0096/P3. Cambios estructurales estabilizados, en especial C/D/E.

## Diseño técnico

Extraer validación de plan al dominio sin dependencia inversa de comprobar.py; preservar CLI y códigos. Descomponer comprobaciones por responsabilidad conservando fachada. Sustituir redirect_stdout global si se confirma conflicto concurrente; fortalecer AST de imports/ciclos. Introducir lint/tipos gradualmente con aprobación de dependencias.

### P3 — Calidad, tipado y modularidad

**Dependencias:** cambios estructurales C/D/E estabilizados; puede dividirse. **Rutas:** `comprobar.py`, `backend/app/repositories/training_plan.py`, `backend/app/domain/`, `backend/tests/unit/test_architecture.py`, servicios.

- P3-A: Inventariar módulos grandes, ciclos, dependencias invertidas, funciones duplicadas y tipos débiles; definir límites y registrar deuda con evidencia, no reescribir todo.
- P3-B: Extraer validación de plan de la dependencia de `comprobar.py` a dominio puro reutilizable; conservar CLI, errores, contrato y pruebas golden; eliminar manipulación de sys.path si ya no necesaria.
- P3-C: Modularizar comprobaciones por responsabilidad conservando CLI y códigos; eliminar `redirect_stdout` global en flujos concurrentes si se confirma el riesgo, sin perder mensajes esperados; fortalecer comprobaciones de arquitectura para imports relativos/absolutos y ciclos reales.
- P3-D: Proponer/introducir lint y tipado Python graduales si se aprueban dependencias, tipar interfaces críticas, aclarar responsabilidades, eliminar código muerto demostrado y documentar decisiones.

Entregable: módulos cohesionados, tests de arquitectura y equivalencia, CLI intacta.

Verificación de aceptación: pruebas golden/contratos/CLI y arquitectura; test concurrente del logging; lint/tipos acordados, sin degradación de latencia ni cambios de comportamiento. No perseguir métricas de líneas por sí mismas.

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

Golden, contratos, CLI, arquitectura, concurrencia y lint/tipos acordados; comparar comportamiento y latencia. Ningún cambio deportivo o funcional incidental.

Reutilizar la metodología corregida por A: commit completo, huella de medidor/fixtures, condiciones equivalentes, seed y fecha, n, p50/p95 cuando suficiente, p99 solo n≥200, separar perfiles y ruido; registrar límites de 20.000. Sin metas absolutas de CI sensibles al hardware. No ejecutar suites de aceptación tras cada tarea: escribir pruebas en la fase de implementación y ejecutarlas al final del bloque aprobado. Precondiciones de seguridad, hooks y mediciones diagnósticas necesarias no se aplazan. La batería común V01–V10 está en ../../plan-ejecucion-backlog.md.

## Entrega

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Actualizar arquitectura, changelog, criterios, fuentes y documentación generada; registrar resultados reales, tareas y pendientes origen; handoff real con receptor Codex, SHA exacto y verificación de transferencia. La auditoría y aprobación final son posteriores.

## Aprobación

Pendiente: no autoriza implementación. Tras aprobar spec, revisar y ejecutar la fase local de plan/tareas/analyze según Spec Kit.
