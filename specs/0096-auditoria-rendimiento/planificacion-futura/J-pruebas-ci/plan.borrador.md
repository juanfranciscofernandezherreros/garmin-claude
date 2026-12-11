# Plan candidato J — Eficacia de pruebas y CI

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Entrada y dependencias

0096/P4, 0096/P7. A y cambios relevantes; coordinar controles con cada spec; configuración remota exige permiso específico.

## Diseño técnico

Inventariar pruebas y cobertura de ramas; priorizar módulos críticos y propiedades. Añadir contratos runtime y casos negativos, evaluar mutación con presupuesto. Definir checks deterministas de consultas, conexiones, bytes y esquema; evitar umbrales de reloj inestables. Proponer workflow estable y required checks, verificar configuración de GitHub sin asumir permisos.

### P4 — Eficacia de pruebas

**Dependencias:** A y cambios de producto que deban cubrirse; coordinar P7.

- P4-A: Inventariar pruebas y medir cobertura por módulo y rama con herramienta aprobada; localizar casos críticos sin prueba y falsos positivos, no imponer 100% artificial.
- P4-B: Añadir tests de propiedades para cálculos/plan/fechas/invariantes, datos faltantes, límites y transacciones; conservar fixtures deterministas, sin salud real.
- P4-C: Añadir contratos runtime y casos de error, concurrencia, invalidación, sincronización falsa, migración/restauración y guardas según cambios aprobados; evitar duplicación de suites.
- P4-D: Evaluar mutación en módulos críticos con presupuesto de tiempo y herramienta aprobada; revisar mutantes supervivientes y reforzar tests de comportamiento, no de implementación incidental.

Entregable: informe de cobertura/eficacia, tests y estrategia de regresión; incorporar P10/P27/P28 según sus fichas.

Verificación de aceptación: suite completa, cobertura inicial/final comparable, propiedades reproducibles, mutantes explicados y defectos representativos detectados; documentar exclusiones y tiempos.

### P7 — CI y prevención de regresiones

**Dependencias:** P10/P27/P28, P4; vincular pendiente 0085/P1 solo si resuelto.

- P7-A: Inspeccionar workflow `.github/workflows/ci.yml`, nombres estables de checks y reglas de protección vigentes; confirmar si hay otros mecanismos antes de afirmar ausencia de protección.
- P7-B: Preparar checks de regresión deterministas: bytes por escenario, conexiones/consultas, esquema de evidencia, equivalencia funcional, fixtures y ausencia de accesos reales; evitar thresholds absolutos ruidosos de tiempo.
- P7-C: Diseñar job de performance optativo/reproducible, artefactos agregados sin datos privados y comparaciones por entorno; revisar cache de dependencias, tiempos y permisos mínimos.
- P7-D: Proponer activar checks requeridos de GitHub con autorización administrativa separada; documentar fallo, reejecución y política de excepciones. No alterar rulesets ni permisos por iniciativa propia.

Entregable: workflow y política de CI aprobados, checks y documentación, evidencia de configuración si autorizada.

Verificación de aceptación: PR de prueba autorizada/ejecución CI, casos de regresión deliberada detectados en fixtures y ejecución normal en verde; confirmar que el check obligatorio funciona. No afirmar CI requerida sin prueba de configuración.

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

Cobertura y mutación antes/después comparables, regresiones deliberadas detectadas, suite final y workflow normal. Confirmar reglas obligatorias con evidencia de configuración y ejecución autorizada; 0085/P1 solo hecho si realmente resuelto.

Reutilizar la metodología corregida por A: commit completo, huella de medidor/fixtures, condiciones equivalentes, seed y fecha, n, p50/p95 cuando suficiente, p99 solo n≥200, separar perfiles y ruido; registrar límites de 20.000. Sin metas absolutas de CI sensibles al hardware. No ejecutar suites de aceptación tras cada tarea: escribir pruebas en la fase de implementación y ejecutarlas al final del bloque aprobado. Precondiciones de seguridad, hooks y mediciones diagnósticas necesarias no se aplazan. La batería común V01–V10 está en ../../plan-ejecucion-backlog.md.

## Entrega

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Actualizar arquitectura, changelog, criterios, fuentes y documentación generada; registrar resultados reales, tareas y pendientes origen; handoff real con receptor Codex, SHA exacto y verificación de transferencia. La auditoría y aprobación final son posteriores.

## Aprobación

Pendiente: no autoriza implementación. Tras aprobar spec, revisar y ejecutar la fase local de plan/tareas/analyze según Spec Kit.
