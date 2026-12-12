---
description: "Tareas candidatas G — Frontend y gráficas"
---

# Tareas candidatas G

**Estado:** borrador de preparación, no aprobado ni ejecutado. **Fecha:** 2026-12-11. **Origen:** 0096 / plan maestro, referencia 561b24f57d60e34b81672cde8343d7416a9691e7.

No es una spec registrada ni reserva número/rama. Tras aprobación de la spec, materializar el plan mediante Spec Kit en la rama del cambio desde origin/main, revisar coherencia con el código vigente y obtener aprobación expresa del plan antes de implementar. Los IDs Tnnn son propuestas locales al bloque.

## Protocolo

Preservar constitución, AGENTS.md, reglas SDD/Git/privacidad y contratos no autorizados a cambiar; no acceder a .env, .garmin_tokens, data/, Garmin ni base real. Pruebas y métricas sintéticas en instancia propia, sin red real. Una rama por cambio, hooks activos, sin git add ., sin push/PR/merge sin permiso. No repetir CI histórica de 0096; las nuevas specs tienen sus propias verificaciones. Los objetivos numéricos son tentativos hasta aprobación de la spec.

Implementar de seguido las unidades aprobadas, preparando pruebas pero sin repetir suites después de cada subtarea. No marcar [X] hasta verificar. Registrar implementado pendiente de verificación, archivos y bloqueos en evidencias/verificacion.md. Si falla una guarda, detener inmediatamente. Las pruebas necesarias para una decisión condicional no son aceptación final y deben hacerse antes de decidir. Las tareas Pn-D de medición/validación se implementan como preparación del instrumento y se ejecutan en la fase final. No modificar el plan aprobado sin decisión del propietario.

## Fase 1 — Preparación

- [ ] T001 Confirmar rama, HEAD, hooks, Spec Kit, aprobaciones, alcance y dependencias (0096/P22, 0096/P23, 0096/P24, 0096/P25, 0096/P26); inventariar rutas, contratos, línea base y riesgos; fijar comandos y criterios. Validar handoff previo si existe. Entregable: research/metodología y mapa de archivos reales. Verificación: Git, guardas y decisiones de alcance conformes antes de editar.

## Fase 2 — Implementación y preparación de pruebas

### P22 — Gráficas de Forma (O11)

**Dependencias:** A y P2, coordinar D. **Rutas:** localizar componentes Forma/ECharts y sus tests.

- [ ] T002 [P22-A] (0096/P22; FR-001) Inventariar gráficas, series, puntos, DOM, actualizaciones, interacciones y dependencias; perfilar causas antes de decidir muestreo o renderizado.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de optimización de Forma y tests.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. carga móvil emulado 2,8 s → meta ≤800 ms p50; cambio móvil 1,2 s y escritorio 194 ms (meta escritorio ≤100 ms); conservar gráficos exactos, accesibilidad y ausencia de fugas.

- [ ] T003 [P22-B] (0096/P22; FR-001) Reducir trabajo redundante mediante configuración, actualización y montaje selectivos, reutilización de instancias y liberación al desmontar; no alterar valores ni suprimir información deportiva.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de optimización de Forma y tests.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. carga móvil emulado 2,8 s → meta ≤800 ms p50; cambio móvil 1,2 s y escritorio 194 ms (meta escritorio ≤100 ms); conservar gráficos exactos, accesibilidad y ausencia de fugas.

- [ ] T004 [P22-C] (0096/P22; FR-001) Si se propone agregación visual o reducción de puntos, aprobar comportamiento, preservar extremos, tooltips, rangos y acceso al detalle; no cambiar renderer solo por moda.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de optimización de Forma y tests.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. carga móvil emulado 2,8 s → meta ≤800 ms p50; cambio móvil 1,2 s y escritorio 194 ms (meta escritorio ≤100 ms); conservar gráficos exactos, accesibilidad y ausencia de fugas.

- [ ] T005 [P22-D] (0096/P22; FR-001) Escribir pruebas de gráficas, datos vacíos, rango/tema/resize, navegación y accesibilidad; preparar perfil CPU×1/×4 y DOM/memoria.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de optimización de Forma y tests.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-001. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. carga móvil emulado 2,8 s → meta ≤800 ms p50; cambio móvil 1,2 s y escritorio 194 ms (meta escritorio ≤100 ms); conservar gráficos exactos, accesibilidad y ausencia de fugas.


### P23 — Reducir renderizados React (O12)

**Dependencias:** P22/P17 según causa. **Rutas:** componentes, hooks, TanStack Query y estado compartido.

- [ ] T006 [P23-A] (0096/P23; FR-002) Identificar renderizados repetidos y sus detonantes con perfilado; registrar componente, acción, coste y frecuencia. No envolver todo en memo indiscriminadamente.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de cambios focalizados y evidencia de causa.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducción de renders/coste en escenarios identificados, sin datos obsoletos, fugas ni regresión de navegación/edición; si no mejora, retirar propuesta o justificar.

- [ ] T007 [P23-B] (0096/P23; FR-002) Estabilizar props, selectores y claves cuando demostrado, separar estado local/compartido, evitar efectos que recalculen sin cambio y mantener identidad correcta.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de cambios focalizados y evidencia de causa.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducción de renders/coste en escenarios identificados, sin datos obsoletos, fugas ni regresión de navegación/edición; si no mejora, retirar propuesta o justificar.

- [ ] T008 [P23-C] (0096/P23; FR-002) Revisar suscripciones y caché cliente, cancelación y dependencia de tema/fecha; evitar stale closures y memoización costosa o incorrecta.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de cambios focalizados y evidencia de causa.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducción de renders/coste en escenarios identificados, sin datos obsoletos, fugas ni regresión de navegación/edición; si no mejora, retirar propuesta o justificar.

- [ ] T009 [P23-D] (0096/P23; FR-002) Escribir tests de cambios reales, renderizado correcto, interacción y estados; preparar contador/perfil y comparar memoria/CPU sin overhead de desarrollo.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de cambios focalizados y evidencia de causa.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-002. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducción de renders/coste en escenarios identificados, sin datos obsoletos, fugas ni regresión de navegación/edición; si no mejora, retirar propuesta o justificar.


### P24 — Filtrado y detalle de actividades (O13)

**Dependencias:** P16, P23 según medición. **Rutas:** vista Actividad, filtros y detalle.

- [ ] T010 [P24-A] (0096/P24; FR-003) Identificar coste de filtrado, ordenación, lista, parseo y detalle; conservar criterios y orden de resultados actuales.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de cambios y pruebas de equivalencia.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. filtro móvil 323 ms → meta inicial ≤150 ms (aspiración ≤100); detalle móvil 787 ms → meta inicial ≤300 ms (aspiración más exigente a validar); escritorio filtro 46 ms no debe degradarse sin explicación.

- [ ] T011 [P24-B] (0096/P24; FR-003) Optimizar derivación de filtros e índices en memoria/selectores si demostrados; evitar recalcular datos inalterados y no bloquear interfaz con trabajo innecesario.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de cambios y pruebas de equivalencia.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. filtro móvil 323 ms → meta inicial ≤150 ms (aspiración ≤100); detalle móvil 787 ms → meta inicial ≤300 ms (aspiración más exigente a validar); escritorio filtro 46 ms no debe degradarse sin explicación.

- [ ] T012 [P24-C] (0096/P24; FR-003) Optimizar apertura de detalle y manejo de peticiones rápidas, estado de carga y cancelación; coordinar P16, conservar selección, teclado y scroll.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de cambios y pruebas de equivalencia.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. filtro móvil 323 ms → meta inicial ≤150 ms (aspiración ≤100); detalle móvil 787 ms → meta inicial ≤300 ms (aspiración más exigente a validar); escritorio filtro 46 ms no debe degradarse sin explicación.

- [ ] T013 [P24-D] (0096/P24; FR-003) Escribir tests de combinaciones de filtros, vacíos, cambio rápido, detalle/404, teclado y comparación; preparar medidas de escritorio y móvil emulado con históricos grandes.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de cambios y pruebas de equivalencia.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-003. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. filtro móvil 323 ms → meta inicial ≤150 ms (aspiración ≤100); detalle móvil 787 ms → meta inicial ≤300 ms (aspiración más exigente a validar); escritorio filtro 46 ms no debe degradarse sin explicación.


### P25 — Virtualización de listas extensas (O14)

**Dependencias:** P24 y evidencia de coste de DOM/listas. Condicional.

- [ ] T014 [P25-A] (0096/P25; FR-004) Medir/inventariar lista extensa, coste DOM, scroll, tamaño y altura variable, foco y lector de pantalla; decidir si compensa frente a paginación o solución existente.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de estudio y cambio condicional con tests.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-004. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. mejora relevante con 2500/5000 o límite, sin romper accesibilidad ni encontrar elementos; descarte motivado si coste/beneficio desfavorable.

- [ ] T015 [P25-B] (0096/P25; FR-004) Diseñar ventana visible y overscan, claves estables, posición y navegación por teclado/lector de pantalla; conservar búsqueda y acceso a cualquier actividad.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de estudio y cambio condicional con tests.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-004. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. mejora relevante con 2500/5000 o límite, sin romper accesibilidad ni encontrar elementos; descarte motivado si coste/beneficio desfavorable.

- [ ] T016 [P25-C] (0096/P25; FR-004) Implementar únicamente alternativa aprobada; justificar nueva librería si imprescindible, tratar resize/tema, selección y recuperación de scroll.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de estudio y cambio condicional con tests.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-004. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. mejora relevante con 2500/5000 o límite, sin romper accesibilidad ni encontrar elementos; descarte motivado si coste/beneficio desfavorable.

- [ ] T017 [P25-D] (0096/P25; FR-004) Preparar pruebas de listas cortas/largas, alturas, foco, teclado, filtro, scroll y detalle; comparar DOM, RAM, CPU y latencia.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de estudio y cambio condicional con tests.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-004. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. mejora relevante con 2500/5000 o límite, sin romper accesibilidad ni encontrar elementos; descarte motivado si coste/beneficio desfavorable.


### P26 — Carga diferida de componentes (O15)

**Dependencias:** P22/P23 y medición de bundle. **Rutas:** Vite, rutas/pestañas, componentes pesados.

- [ ] T018 [P26-A] (0096/P26; FR-005) Inventariar chunks, dependencias y pesos brutos/comprimidos (base 1,11 MB / 358 kB); identificar componentes no usados en carga inicial y waterfall de red.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de chunks y guía, pruebas.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-005. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducción medible de carga inicial sin degradación injustificada de primera navegación; comparar bruto/comprimido y caché fría/caliente, no contar solo tamaño total.

- [ ] T019 [P26-B] (0096/P26; FR-005) Diseñar división por rutas/componentes y precarga solo cuando compense; mantener estados de carga y evitar penalizar cambio de pestaña o duplicar dependencias.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de chunks y guía, pruebas.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-005. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducción medible de carga inicial sin degradación injustificada de primera navegación; comparar bruto/comprimido y caché fría/caliente, no contar solo tamaño total.

- [ ] T020 [P26-C] (0096/P26; FR-005) Implementar carga diferida de candidatos aprobados, gestionar error de chunk y actualización de build; no añadir recursos remotos ni cambiar configuración por moda.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de chunks y guía, pruebas.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-005. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducción medible de carga inicial sin degradación injustificada de primera navegación; comparar bruto/comprimido y caché fría/caliente, no contar solo tamaño total.

- [ ] T021 [P26-D] (0096/P26; FR-005) Escribir pruebas de primera carga, navegación fría/caliente, chunk fallido, tema, accesibilidad y build; preparar comparación de bytes, peticiones y contenido visible.
  - **Dependencias:** T001 y precondiciones indicadas en la ficha; realizar las unidades del pendiente en orden salvo independencia demostrada. Confirmar dependencias entre pendientes antes de editar; evitar ciclos de planificación (inventario/estudio preceden cambios condicionales).
  - **Entregable:** parte correspondiente de chunks y guía, pruebas.
  - **Cierre verificable:** conservar evidencia específica de esta unidad y vincularla a SC-005. Escribir los tests o instrumentos correspondientes durante esta fase; ejecutar aceptación en fase 3. reducción medible de carga inicial sin degradación injustificada de primera navegación; comparar bruto/comprimido y caché fría/caliente, no contar solo tamaño total.


## Fase 3 — Batería final agrupada

- [ ] T022 V01–V05: revisar diff, privacidad, alcance, hooks; ejecutar tests nuevos, integración PostgreSQL efímera, golden/contratos, arquitectura, frontend y navegador aplicables. Registrar comandos, códigos, recuentos, omisiones y motivos. No usar datos reales. (FR-006)
- [ ] T023 V06: ejecutar verificación de rendimiento y criterios particulares del bloque, con evidencia reproducible. Forma móvil emulado 2,8 s → meta ≤800 ms; filtro 323 → ≤150 ms, detalle 787 → ≤300 ms, escritorio Forma 194 → ≤100 ms. Matriz diez pestañas × tres viewports × temas × modos; CPU ×1/×4 separados; DOM, bundle, bytes, latencia sintética y accesibilidad. Si no aplica un benchmark, justificarlo; no inventar resultado. Repetir solo selección necesaria.
- [ ] T024 V07: actualizar ARQUITECTURA.md, CHANGELOG.md, docs/criterios.md, docs/fuente/historial.json y fuentes/README según cambio; regenerar con docs/generar.py sin sincronizar. No declarar cierre anticipado.
- [ ] T025 V08: ejecutar comprobar.py ci completa de esta nueva spec después de regenerar documentación, y comprobaciones specs/docs/git aplicables. Corregir fallos propios y reejecutar lo necesario; mantener evidencia real. No repetir CI de 0096.
- [ ] T026 V09: revisar evidencia de cada tarea T002–T021 y criterios SC-001, SC-002, SC-003, SC-004, SC-005; marcar solo las verificadas y actualizar 0096/Pn conforme a SDD, sin cerrar padres incompletos. Si se descarta una propuesta, documentar decisión aprobada y no fingir beneficio. Registrar los bloqueos.

## Fase 4 — Transferencia y cierre

- [ ] T027 V10: dejar commit de implementación/verificación y handoff.md real, receptor Codex, estado verificación, SHA exacto, comandos/resultados, riesgos y siguientes pasos; validar comprobar.py transferencia. Señal «LISTO PARA CODEX: SÍ» solo si recepción válida y sin bloqueos de verificación. Si no, «NO» y causa. (SC-006)
- [ ] T028 Auditoría independiente por Codex en sesión nueva, solo audit.md; validar comprobar.py auditoria; Claude corrige si corresponde. Obtener aprobación final, registrar cierre/documentación y vigencia del commit auditado. Coordinar marcado final y cierre conforme a SDD; resumen, sin push/PR/merge/etiqueta hasta autorización específica.

## Trazabilidad

| Pendiente | Requisito | Criterio | Tareas de implementación |
|---|---|---|---|
| 0096/P22 | FR-001 | SC-001 | T002, T003, T004, T005 |
| 0096/P23 | FR-002 | SC-002 | T006, T007, T008, T009 |
| 0096/P24 | FR-003 | SC-003 | T010, T011, T012, T013 |
| 0096/P25 | FR-004 | SC-004 | T014, T015, T016, T017 |
| 0096/P26 | FR-005 | SC-005 | T018, T019, T020, T021 |
| Transversal | FR-006 | SC-006 | T001 y fase final |

Estado: todas pendientes. Las tareas comunes son una propuesta de desglose; al materializarlas confirmar la última fase fija del SDD y separar auditoría/cierre si las reglas lo exigen. No generar un handoff ficticio.
