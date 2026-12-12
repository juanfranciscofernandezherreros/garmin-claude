# Plan candidato G — Frontend y gráficas

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Entrada y dependencias

0096/P22, 0096/P23, 0096/P24, 0096/P25, 0096/P26. A; coordinar P16/P17 con C/D; dividir si el riesgo aconseja; no bloquear mejoras de Forma independientes.

## Diseño técnico

Perfilar Forma y Actividad; optimizar composición de ECharts, cantidad de elementos, estado y memoización basada en causa. Preservar datos exactos y foco; virtualización/carga diferida solo con evidencia previa, cuidando primera navegación y errores de chunk. Evitar rediseño no aprobado; conservar carga/error/vacío y contrato. Los pendientes condicionales se resuelven o descartan con evidencia.

### P22 — Gráficas de Forma (O11)

**Dependencias:** A y P2, coordinar D. **Rutas:** localizar componentes Forma/ECharts y sus tests.

- P22-A: Inventariar gráficas, series, puntos, DOM, actualizaciones, interacciones y dependencias; perfilar causas antes de decidir muestreo o renderizado.
- P22-B: Reducir trabajo redundante mediante configuración, actualización y montaje selectivos, reutilización de instancias y liberación al desmontar; no alterar valores ni suprimir información deportiva.
- P22-C: Si se propone agregación visual o reducción de puntos, aprobar comportamiento, preservar extremos, tooltips, rangos y acceso al detalle; no cambiar renderer solo por moda.
- P22-D: Escribir pruebas de gráficas, datos vacíos, rango/tema/resize, navegación y accesibilidad; preparar perfil CPU×1/×4 y DOM/memoria.

Entregable: optimización de Forma y tests.

Verificación de aceptación: carga móvil emulado 2,8 s → meta ≤800 ms p50; cambio móvil 1,2 s y escritorio 194 ms (meta escritorio ≤100 ms); conservar gráficos exactos, accesibilidad y ausencia de fugas.

### P23 — Reducir renderizados React (O12)

**Dependencias:** P22/P17 según causa. **Rutas:** componentes, hooks, TanStack Query y estado compartido.

- P23-A: Identificar renderizados repetidos y sus detonantes con perfilado; registrar componente, acción, coste y frecuencia. No envolver todo en memo indiscriminadamente.
- P23-B: Estabilizar props, selectores y claves cuando demostrado, separar estado local/compartido, evitar efectos que recalculen sin cambio y mantener identidad correcta.
- P23-C: Revisar suscripciones y caché cliente, cancelación y dependencia de tema/fecha; evitar stale closures y memoización costosa o incorrecta.
- P23-D: Escribir tests de cambios reales, renderizado correcto, interacción y estados; preparar contador/perfil y comparar memoria/CPU sin overhead de desarrollo.

Entregable: cambios focalizados y evidencia de causa.

Verificación de aceptación: reducción de renders/coste en escenarios identificados, sin datos obsoletos, fugas ni regresión de navegación/edición; si no mejora, retirar propuesta o justificar.

### P24 — Filtrado y detalle de actividades (O13)

**Dependencias:** P16, P23 según medición. **Rutas:** vista Actividad, filtros y detalle.

- P24-A: Identificar coste de filtrado, ordenación, lista, parseo y detalle; conservar criterios y orden de resultados actuales.
- P24-B: Optimizar derivación de filtros e índices en memoria/selectores si demostrados; evitar recalcular datos inalterados y no bloquear interfaz con trabajo innecesario.
- P24-C: Optimizar apertura de detalle y manejo de peticiones rápidas, estado de carga y cancelación; coordinar P16, conservar selección, teclado y scroll.
- P24-D: Escribir tests de combinaciones de filtros, vacíos, cambio rápido, detalle/404, teclado y comparación; preparar medidas de escritorio y móvil emulado con históricos grandes.

Entregable: cambios y pruebas de equivalencia.

Verificación de aceptación: filtro móvil 323 ms → meta inicial ≤150 ms (aspiración ≤100); detalle móvil 787 ms → meta inicial ≤300 ms (aspiración más exigente a validar); escritorio filtro 46 ms no debe degradarse sin explicación.

### P25 — Virtualización de listas extensas (O14)

**Dependencias:** P24 y evidencia de coste de DOM/listas. Condicional.

- P25-A: Medir/inventariar lista extensa, coste DOM, scroll, tamaño y altura variable, foco y lector de pantalla; decidir si compensa frente a paginación o solución existente.
- P25-B: Diseñar ventana visible y overscan, claves estables, posición y navegación por teclado/lector de pantalla; conservar búsqueda y acceso a cualquier actividad.
- P25-C: Implementar únicamente alternativa aprobada; justificar nueva librería si imprescindible, tratar resize/tema, selección y recuperación de scroll.
- P25-D: Preparar pruebas de listas cortas/largas, alturas, foco, teclado, filtro, scroll y detalle; comparar DOM, RAM, CPU y latencia.

Entregable: estudio y cambio condicional con tests.

Verificación de aceptación: mejora relevante con 2500/5000 o límite, sin romper accesibilidad ni encontrar elementos; descarte motivado si coste/beneficio desfavorable.

### P26 — Carga diferida de componentes (O15)

**Dependencias:** P22/P23 y medición de bundle. **Rutas:** Vite, rutas/pestañas, componentes pesados.

- P26-A: Inventariar chunks, dependencias y pesos brutos/comprimidos (base 1,11 MB / 358 kB); identificar componentes no usados en carga inicial y waterfall de red.
- P26-B: Diseñar división por rutas/componentes y precarga solo cuando compense; mantener estados de carga y evitar penalizar cambio de pestaña o duplicar dependencias.
- P26-C: Implementar carga diferida de candidatos aprobados, gestionar error de chunk y actualización de build; no añadir recursos remotos ni cambiar configuración por moda.
- P26-D: Escribir pruebas de primera carga, navegación fría/caliente, chunk fallido, tema, accesibilidad y build; preparar comparación de bytes, peticiones y contenido visible.

Entregable: chunks y guía, pruebas.

Verificación de aceptación: reducción medible de carga inicial sin degradación injustificada de primera navegación; comparar bruto/comprimido y caché fría/caliente, no contar solo tamaño total.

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

Forma móvil emulado 2,8 s → meta ≤800 ms; filtro 323 → ≤150 ms, detalle 787 → ≤300 ms, escritorio Forma 194 → ≤100 ms. Matriz diez pestañas × tres viewports × temas × modos; CPU ×1/×4 separados; DOM, bundle, bytes, latencia sintética y accesibilidad.

Reutilizar la metodología corregida por A: commit completo, huella de medidor/fixtures, condiciones equivalentes, seed y fecha, n, p50/p95 cuando suficiente, p99 solo n≥200, separar perfiles y ruido; registrar límites de 20.000. Sin metas absolutas de CI sensibles al hardware. No ejecutar suites de aceptación tras cada tarea: escribir pruebas en la fase de implementación y ejecutarlas al final del bloque aprobado. Precondiciones de seguridad, hooks y mediciones diagnósticas necesarias no se aplazan. La batería común V01–V10 está en ../../plan-ejecucion-backlog.md.

## Entrega

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Actualizar arquitectura, changelog, criterios, fuentes y documentación generada; registrar resultados reales, tareas y pendientes origen; handoff real con receptor Codex, SHA exacto y verificación de transferencia. La auditoría y aprobación final son posteriores.

## Aprobación

Pendiente: no autoriza implementación. Tras aprobar spec, revisar y ejecutar la fase local de plan/tareas/analyze según Spec Kit.
