---

description: "Tareas de la spec 0081: comparar entrenamientos y evolución del rendimiento"
---

# Tareas: Comparar entrenamientos y evolución del rendimiento

**Entrada**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md), [data-model.md](data-model.md), [quickstart.md](quickstart.md) | **Rama**: `feature/0081-comparar-entrenamientos`

**Organización**: por historia; `[X]` solo lo verificado; commit al terminar cada fase con `feat(0081): …` o `docs(0081): …`.

## Fase 1: Preparación

- [X] T001 Commit del plan aprobado y de las tareas (`docs(0081): plan aprobado y tareas`)

## Fase 2: Base (lógica sin DOM)

- [X] T002 `ui/comparar.js`: familias de métricas por tipo, `compararActividades(a, b)` con filas, diferencias, porcentajes, `sinDatos`, condiciones parecidas, avisos y colores (decisiones 3, 4 y 5 de `research.md`)
- [X] T003 `ui/comparar.js`: `resumenComparacion(c)` y `textoParaClaude(c)` (decisión 8), sin nombre, fecha exacta ni lugar
- [X] T004 `ui/comparar_pruebas.js` y modo `comparar` de `comprobar.py` (decisión 9), con los casos de la spec: 6:00 → 5:30, ceros, «Sin datos», deportes distintos, cautela, FC, fuerza, ciclismo y resumen sin métricas inventadas
- [X] T005 Verificar SC-002 con `comprobar.py comparar` y commit `feat(0081): lógica de la comparación y sus pruebas`

## Fase 3: Historias 1 y 4 - Elegir y comparar (P1/P2) 🎯

- [X] T006 [US1][US4] `build_dashboard.py`: incrustar `ui/comparar.js`; botón «Comparar entrenamientos», modo de selección (`st.cmp`), actividades de otro deporte atenuadas con aviso, barra «N de 2 · Comparar · Cancelar» y avisos de sin actividades y una sola (decisión 7)
- [X] T007 [US1] Pantalla de comparación en el panel `#dr`: cabecera con las dos actividades y la referencia, tabla de métricas, «Sin datos», «—» y «← Volver» al modo de selección
- [X] T008 [US1] Verificar SC-001, SC-003, SC-005, SC-006 y SC-007 en el navegador y commit `feat(0081): elegir y comparar dos entrenamientos`

## Fase 4: Historia 2 - Mejoras y empeoramientos de un vistazo (P1)

- [X] T009 [US2] Barras divergentes y colores `var(--ok|--bad|--neutral)` por fila; aviso de cautela arriba (decisión 6); estilos claros y oscuros y a 375 px
- [X] T010 [US2] Verificar en el navegador y commit `feat(0081): colores y barras de la comparación`

## Fase 5: Historia 3 - Resumen en lenguaje sencillo (P2)

- [X] T011 [US3] Resumen con «Preparando el resumen…», mensaje de error y «Reintentar»; botón «Copiar para Claude» con aviso y alternativa de texto para copiar a mano
- [X] T012 [US3] Verificar SC-004 (5 comparaciones reales) y SC-008 (fallo forzado) y commit `feat(0081): resumen y copiar para Claude`

## Fase 6: App nativa

- [X] T013 `android/paridad.json`: tarjetas de la comparación con `estado: "pendiente"` (FR-018, P4); `comprobar.py android` sin errores

## Fase N: Registro y cierre (fija)

- [ ] T014 `comprobar.py` `comparar`, `dashboard`, `android`, `coherencia`, `reglas` y `specs` en OK; generación sin sincronizar en OK (SC-009)
- [ ] T015 Navegador: pestaña Actividad en escritorio y a 375 px, claro y oscuro, consola sin errores; Hoy, Resumen y Forma sin cambios
- [ ] T016 `ARQUITECTURA.md` y `docs/fuente/` (fichero nuevo, funciones, modo `comparar`) y `python docs/generar.py`
- [ ] T017 `CHANGELOG.md`, `docs/criterios.md` (SC-001 a SC-009), `docs/fuente/historial.json` y «Estado del producto» de `specs/README.md`
- [ ] T018 Pendientes revisados (P1, P2 y P4 siguen `pendiente`); `**Estado**: cerrada` y línea de cierre; commit `docs(0081): documentación y cierre de la spec`
- [ ] T019 Enseñar ficheros, commits y comprobaciones y pedir el «pásalo»

## Análisis (`/speckit-analyze`, 2026-12-06)

Cobertura: cada FR tiene tarea (FR-001/002/003/015/016 → T006; FR-004/005/006/008/009/010 → T002 y T007; FR-007/017 → T009 y T015; FR-011/012/019 → T003 y T011; FR-013/014 → T007 y T008; FR-018 → T013) y cada SC se verifica en T005, T008, T010, T012 o T014. Sin contradicciones entre spec, plan y tareas; la única excepción a la constitución (VI, app nativa pendiente) está aprobada en la spec y anotada en el plan.
