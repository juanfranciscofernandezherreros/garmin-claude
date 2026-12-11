# Plan candidato M — Diseño y accesibilidad

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Entrada y dependencias

0096/P8. G verificado; coordinar P4 y cierre P2.

## Diseño técnico

Auditar diez pestañas con criterios por vista y tema; conservar contenido, flujos y estilo aprobado; diseñar mejoras focalizadas y snapshots deterministas. Verificar semántica, foco, teclado, contraste, estados y layout. Revisión manual real registrada, no inferida de axe; separar cambios visuales de optimización.

### P8 — Diseño, accesibilidad y regresiones visuales

**Dependencias:** P22–P26/P2; coordinar P4.

- P8-A: Inventariar diez pestañas, estados y temas; recuperar baseline 0094 y detectar cambios visuales intencionales. Definir resoluciones y fixtures estables, fuentes y animaciones controladas.
- P8-B: Diseñar mejoras por pestaña basadas en problemas observados, consistencia de componentes, contraste, jerarquía, tamaños táctiles y responsividad; no imponer un rediseño no aprobado.
- P8-C: Preparar snapshots de referencia sintéticos y tolerancias razonadas; automatizar axe, foco, teclado, nombres accesibles, scroll horizontal y casos de error; documentar revisión humana/lector de pantalla real si corresponde.
- P8-D: Integrar controles de regresión visual y accesibilidad con P7, diferenciando cambios aprobados de diferencias accidentales.

Entregable: inventario, cambios UI aprobados, capturas/snapshots sintéticos y criterios por pestaña.

Verificación de aceptación: matriz escritorio/tableta/móvil y temas, Playwright/axe, teclado y revisión manual registrada (no fingirla); no perder contenido ni rendimiento.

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

Matriz de tres viewports y dos temas, capturas sintéticas sin datos reales, comparación visual, Playwright/axe, teclado y revisión manual; no regresión de latencia ni contenido.

Reutilizar la metodología corregida por A: commit completo, huella de medidor/fixtures, condiciones equivalentes, seed y fecha, n, p50/p95 cuando suficiente, p99 solo n≥200, separar perfiles y ruido; registrar límites de 20.000. Sin metas absolutas de CI sensibles al hardware. No ejecutar suites de aceptación tras cada tarea: escribir pruebas en la fase de implementación y ejecutarlas al final del bloque aprobado. Precondiciones de seguridad, hooks y mediciones diagnósticas necesarias no se aplazan. La batería común V01–V10 está en ../../plan-ejecucion-backlog.md.

## Entrega

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Actualizar arquitectura, changelog, criterios, fuentes y documentación generada; registrar resultados reales, tareas y pendientes origen; handoff real con receptor Codex, SHA exacto y verificación de transferencia. La auditoría y aprobación final son posteriores.

## Aprobación

Pendiente: no autoriza implementación. Tras aprobar spec, revisar y ejecutar la fase local de plan/tareas/analyze según Spec Kit.
