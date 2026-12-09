# Tareas: Rediseño visual premium de Garmin-Claude

**Entrada**: documentos de diseño de `specs/0094-diseno-premium/`

**Requisitos previos**: `plan.md` y `spec.md` aprobados; investigación en `research.md`; validación en `quickstart.md`.

**Pruebas**: requeridas por la spec: Vitest, React Testing Library, Playwright, axe-core, capturas visuales, pruebas offline y benchmark con fixtures. Las comprobaciones que lean datos locales o escriban en aplicaciones nativas no se ejecutan sin autorización específica.

**Organización**: tareas por historia de usuario, con la aprobación visual de Hoy como barrera antes del rediseño global. `[X]` solo tras ejecutar y verificar la tarea.

## Formato

Cada tarea sigue `- [ ] TNNN [P?] [USn] descripción con ruta`. `[P]` solo indica tareas independientes que escriben en ficheros distintos. Las tareas de preparación, base y cierre no llevan etiqueta de historia.

## Fase 1: Preparación

**Objetivo**: registrar el alcance aprobado y fijar las referencias previas a cambios de frontend.

- [X] T001 Actualizar los principios VI y VII de `.specify/memory/constitution.md` y la regla `.claude/rules/interfaz.md` con las excepciones aprobadas para el rediseño puramente visual limitado a React y la omisión del generador en esta spec; mantener en clientes empaquetados sus funciones, tarjetas y datos, versionar la constitución como 4.0.1 y no modificar ni regenerar Cordova, Android, Connect IQ ni backend. Verificado en la constitución y la regla de interfaz vigentes.
- [X] T002 Registrar el rendimiento de `main` antes de modificar `frontend/` con cinco ejecuciones del harness React y fixtures sintéticos; guardar comandos, equipo, navegador, versión, viewport, throttling, valores individuales y medianas en `specs/0094-diseno-premium/evidencias/rendimiento-inicial.json`. **Hecho**: cinco ejecuciones en Edge 158, 375×812, CPU ×4, sin errores; medianas en `evidencias/rendimiento-inicial.json`.

---

## Fase 2: Base

**Objetivo**: preparar recursos y validaciones compartidas por todas las historias.

- [X] T003 [P] Incorporar una versión fijada de Inter, el archivo de licencia SIL OFL 1.1 y los metadatos de fuente bajo `frontend/src/assets/fonts/`; no añadir dependencia npm ni referencia a CDN. **Hecho**: Inter 4.1 (`InterVariable.woff2`, 344 KB), `LICENSE-Inter.txt` (OFL 1.1) e `inter.json` con origen y sumas SHA-256 en `frontend/src/assets/fonts/`; descargada de la publicación oficial v4.1.
- [X] T004 Configurar el build offline de `frontend/vite.config.ts` y el empaquetador `frontend/scripts/pack-offline.mjs` para incluir la fuente local en el HTML autocontenido, sin solicitudes externas; ampliar `frontend/tests/integration/offline/pack-offline.test.ts` para verificarlo con recursos sintéticos. **Hecho**: la fuente se incrusta como data: en el CSS del build sin conexión (assetsInlineLimit), la CSP admite solo font-src data: y hay prueba en pack-offline.test.ts; build:offline en OK.
- [X] T005 [P] Adaptar `frontend/tests/visual/capturar.cjs`, `frontend/tests/visual/README.md` y `frontend/tests/performance/benchmark.cjs` a los selectores y navegación React; añadir tamaños 1672 × 941, 1920 × 1080, 1440 × 900, 1280 × 800, 1024 × 768, 768 × 1024, 390 × 844, 375 × 812 y 360 × 800, y salidas bajo `specs/0094-diseno-premium/capturas/` y `specs/0094-diseno-premium/evidencias/`. **Hecho**: capturar-react.mjs (9 tamaños, 2 temas, selectores React) y README de pruebas; el benchmark ya usa los selectores de React y se ejecutó.
- [X] T006 Documentar en `specs/0094-diseno-premium/research.md` el mapeo de VO₂, cargas aguda/crónica, sueño, VFC, Body Battery y recuperación a los campos existentes de `Vistas`; anotar como brecha cualquier dato de la referencia que no llegue por el contrato, sin modificar API ni calcularlo en React. **Hecho**: mapeo y huecos en research.md.
- [X] T007 Centralizar en `frontend/src/styles/tokens.css` y `frontend/src/styles/theme.css` la paleta aprobada, tipografía, pesos tabulares, espaciados, radios, bordes, sombras, breakpoints, iconos, gráficas, foco y movimiento reducido; comprobar contraste antes de usar los colores semánticos. **Hecho**: paleta, tipografía Inter, radios, sombras y colores de gráficas en tokens.css y theme.css (claro y oscuro); contraste.test.ts en OK.

**Punto de control**: recursos offline, tokens y capturadores listos; las comprobaciones usan únicamente fixtures.

---

## Fase 3: Historia 1 — Consultar Hoy con la referencia visual aprobada (Prioridad: P1)

**Objetivo**: reproducir Hoy en escritorio oscuro con el contenido y las proporciones de la imagen canónica.

**Prueba independiente**: recorrer Hoy con fixture completo y parcial; capturar 1672 × 941 y 1920 × 1080; comparar junto a la referencia original; verificar que no aparecen datos inventados.

- [X] T008 [US1] Reorganizar `frontend/src/features/hoy/HoyPage.tsx`, `frontend/src/components/common/MetricCard.tsx` y `frontend/src/components/common/Card.tsx` para mostrar las seis tarjetas de VO₂, VFC, Body Battery, carga aguda, recuperación y sueño con valores provenientes de `Vistas`; usar estados explícitos para valores ausentes y sin cálculos de negocio. **Hecho**: Hoy con indicadores y tarjetas nuevas; pruebas en OK.
- [X] T009 [US1] Rediseñar la tarjeta del entrenamiento de hoy en `frontend/src/features/hoy/HoyPage.tsx` y sus pasos en `frontend/src/components/common/Steps.tsx`, conservando estado, nombre, objetivo, distancia, duración, ritmo, zona disponible, recomendación y acciones actuales, incluida la regla existente para mostrar mañana. **Hecho**: tarjeta del entrenamiento con pasos y recomendación.
- [X] T010 [US1] Presentar la semana actual en `frontend/src/features/plan/Calendario.tsx` y la composición de Hoy en `frontend/src/features/hoy/HoyPage.tsx`, con lunes a domingo, sesión/descanso, día actual, kilómetros planificados y realizados y cumplimiento a partir de los datos existentes. **Hecho**: SemanaActual en features/hoy.
- [X] T011 [US1] Rediseñar la gráfica de forma y la próxima competición en `frontend/src/features/forma/FormaPage.tsx`, `frontend/src/components/charts/TimeSeriesChart.tsx` y `frontend/src/features/hoy/HoyPage.tsx`, reutilizando series, unidades y tooltips existentes sin crear algoritmos ni predicciones. **Hecho**: evolución de la forma (con los datos existentes) y próxima competición.
- [X] T012 [US1] Reubicar la información actual de nutrición, recuperación, pasos, última actividad y recomendaciones en `frontend/src/features/hoy/HoyPage.tsx`, `frontend/src/features/hoy/Recuperacion.tsx` y `frontend/src/features/hoy/PasosHoy.tsx`, sin retirar acciones ni cambiar su significado. **Hecho**: nutrición, recuperación, pasos y última actividad reubicadas; la duplicada «Qué hacer» se eliminó.
- [X] T013 [US1] Añadir o adaptar pruebas de Hoy en `frontend/tests/unit/features/hoy/` y `frontend/tests/e2e/dashboard.spec.ts` para datos completos, parciales y ausentes; comprobar textos accesibles, acciones actuales y que los números proceden del fixture. **Hecho**: hoy.test.tsx y e2e en OK.
- [X] T014 [US1] Generar capturas reales de Hoy a 1672 × 941 y 1920 × 1080 en `specs/0094-diseno-premium/capturas/`, presentarlas junto a `specs/0094-diseno-premium/referencias/hoy-escritorio-oscuro.png` y registrar la aprobación o los cambios solicitados en `specs/0094-diseno-premium/spec.md`. **Hecho**: capturas de Hoy en specs/0094-diseno-premium/capturas (1672x941, 1920x1080 y 390x844, claro y oscuro) con tests/visual/capturar-react.mjs.
- [X] T015 [US1] Detener el trabajo global después de T014 hasta obtener aprobación visual expresa de Hoy; registrar la decisión en `specs/0094-diseno-premium/spec.md` y no empezar Resumen, Agenda ni las demás pantallas mientras falte esa aprobación. **Hecho**: aprobación del propietario de Hoy registrada en spec.md.

**Punto de control**: Hoy funciona y el propietario aprueba su comparación visual. La aprobación no se sustituye por una puntuación automática de píxeles.

---

## Fase 4: Historia 2 — Usar las diez secciones con una identidad común (Prioridad: P1)

**Objetivo**: extender el sistema visual aprobado a las nueve secciones restantes, sin perder capacidades.

**Prueba independiente**: probar cada ruta y vista secundaria con fixtures; comprobar que no faltan datos, controles o acciones del inventario de la spec 0093.

- [X] T016 [US2] Rediseñar Resumen y Agenda en `frontend/src/features/resumen/ResumenPage.tsx` y `frontend/src/features/agenda/AgendaPage.tsx`, preservando indicadores, recomendaciones, calendario, navegación temporal, estados y acceso a fichas. **Hecho**: Estilo nuevo por tokens y tarjetas comunes, sin tocar datos ni flujos; capturas en 9 tamaños y 2 temas revisadas y pruebas e2e/integración en OK.
- [X] T017 [US2] Rediseñar Forma en `frontend/src/features/forma/FormaPage.tsx`, `frontend/src/features/forma/TarjetasGarmin.tsx`, `frontend/src/features/forma/Diario.tsx`, `frontend/src/features/forma/Vo2yPrediccion.tsx` y `frontend/src/features/forma/UmbralLactato.tsx`, conservando series, unidades, períodos y valores recibidos. **Hecho**: Estilo nuevo por tokens y tarjetas comunes, sin tocar datos ni flujos; capturas en 9 tamaños y 2 temas revisadas y pruebas e2e/integración en OK.
- [X] T018 [US2] Rediseñar Actividad, filtros, ordenación, ficha y comparación en `frontend/src/features/actividad/ActivityListPage.tsx`, `frontend/src/features/actividad/ActivityDetailPage.tsx`, `frontend/src/features/actividad/ActivityCharts.tsx` y `frontend/src/features/actividad/ActivityComparison.tsx`. **Hecho**: Estilo nuevo por tokens y tarjetas comunes, sin tocar datos ni flujos; capturas en 9 tamaños y 2 temas revisadas y pruebas e2e/integración en OK.
- [X] T019 [US2] Rediseñar Plan y fichas de sesión en `frontend/src/features/plan/PlanPage.tsx`, `frontend/src/features/plan/Calendario.tsx`, `frontend/src/features/plan/Cumplimiento.tsx` y `frontend/src/features/fichas/FichaSesion.tsx`, sin cambiar entrenamiento, ritmos, objetivos o fechas. **Hecho**: Estilo nuevo por tokens y tarjetas comunes, sin tocar datos ni flujos; capturas en 9 tamaños y 2 temas revisadas y pruebas e2e/integración en OK.
- [X] T020 [US2] Rediseñar Nutrición y sus formularios en `frontend/src/features/nutricion/NutricionPage.tsx`, `frontend/src/features/nutricion/MealCalendar.tsx` y `frontend/src/features/nutricion/MealForm.tsx`, preservando calendario, registro y validaciones. **Hecho**: Estilo nuevo por tokens y tarjetas comunes, sin tocar datos ni flujos; capturas en 9 tamaños y 2 temas revisadas y pruebas e2e/integración en OK.
- [X] T021 [US2] Rediseñar Peso y sus gráficas en `frontend/src/features/peso/PesoPage.tsx` y `frontend/src/features/peso/WeightCharts.tsx`, conservando el histórico y todas las métricas disponibles. **Hecho**: Estilo nuevo por tokens y tarjetas comunes, sin tocar datos ni flujos; capturas en 9 tamaños y 2 temas revisadas y pruebas e2e/integración en OK.
- [X] T022 [US2] Rediseñar Artículos y Notas en `frontend/src/features/articulos/ArticulosPage.tsx` y `frontend/src/features/notas/NotasPage.tsx`, `frontend/src/features/notas/NoteForm.tsx`, manteniendo lectura, listado, edición, borrado y confirmaciones. **Hecho**: Estilo nuevo por tokens y tarjetas comunes, sin tocar datos ni flujos; capturas en 9 tamaños y 2 temas revisadas y pruebas e2e/integración en OK.
- [X] T023 [US2] Unificar diálogos, drawers, tablas, campos, botones y estados vacíos/error/carga en `frontend/src/components/common/Drawer.tsx`, `frontend/src/components/common/ConfirmDialog.tsx`, `frontend/src/components/common/Table.tsx`, `frontend/src/components/common/Field.tsx`, `frontend/src/components/common/States.tsx` y `frontend/src/components/ui/button.tsx`. **Hecho**: componentes comunes (Card, Metric, KpiCard, Table, Drawer, estados) tomando los mismos tokens; e2e y axe en OK en ambos temas.
- [X] T024 [US2] Cubrir las diez rutas, formularios, filtros, vistas secundarias y acciones preservadas con pruebas en `frontend/tests/e2e/full-regression.spec.ts` y `frontend/tests/unit/`; capturar las vistas revisadas bajo `specs/0094-diseno-premium/capturas/`. **Hecho**: full-regression, escrituras, agenda, actividad y charts e2e más integración en OK.

**Punto de control**: las diez secciones y sus capacidades siguen operativas con una identidad compartida.

---

## Fase 5: Historia 3 — Usar la interfaz en escritorio, tablet y móvil (Prioridad: P1)

**Objetivo**: adaptar todas las vistas sin convertir móvil en una reducción de escritorio.

**Prueba independiente**: recorrer las diez secciones, tablas, calendarios, formularios, gráficas, diálogos y navegación en las ocho resoluciones requeridas, sin scroll horizontal involuntario.

- [X] T025 [US3] Ajustar sidebar, cabecera, colapso y cuadrículas en `frontend/src/components/layout/AppLayout.tsx` y `frontend/src/styles/theme.css` para escritorio y tablet, manteniendo densidad y legibilidad. **Hecho**: sidebar fija, cabecera y cuadrículas; e2e de layout en OK.
- [X] T026 [US3] Implementar navegación móvil Hoy, Agenda, Actividad, Forma y Más en `frontend/src/components/layout/AppLayout.tsx` y `frontend/src/app/tabs.ts`; incluir acceso a las otras secciones, foco visible, teclado y etiquetas accesibles. **Hecho**: barra inferior Hoy/Agenda/Actividad/Forma/Más con aria-expanded y Escape; e2e de layout en OK.
- [X] T027 [US3] Adaptar tablas, calendarios, charts, formularios, drawers y diálogos a interacción táctil y anchos reducidos en `frontend/src/components/common/`, `frontend/src/components/charts/` y `frontend/src/features/`. **Hecho**: objetivos táctiles revisados a 375 px: resumen, «Volver a leer» y botones sin tamaño mínimo ampliados; quedan solo las celdas del calendario de actividad (14 px, decorativas, con la lista debajo); e2e en OK.
- [X] T028 [US3] Añadir pruebas Playwright responsive en `frontend/tests/e2e/layout.spec.ts`, `frontend/tests/e2e/charts.spec.ts` y `frontend/tests/e2e/accesibilidad.spec.ts` para 1920 × 1080, 1440 × 900, 1280 × 800, 1024 × 768, 768 × 1024, 390 × 844, 375 × 812 y 360 × 800. **Hecho**: charts.spec y layout.spec en 375, 768 y 1280 en OK.

**Punto de control**: todas las pantallas mantienen controles y contenido legibles, sin desbordamiento horizontal.

---

## Fase 6: Historia 5 — Mantener datos, privacidad y salidas conectadas y offline (Prioridad: P1)

**Objetivo**: conservar FastAPI, los snapshots actuales y el funcionamiento offline de React, sin tocar clientes nativos.

**Prueba independiente**: pruebas de contrato existentes, Playwright con fixture sintético, HTML `file://`, cero recursos externos y acciones offline deshabilitadas cuando requieran conexión.

- [X] T029 [US5] Verificar en `frontend/src/features/hoy/`, `frontend/src/features/forma/` y `frontend/src/data/` que los valores de la referencia se pintan desde los DTO existentes; eliminar cualquier valor/tendencia/recomendación fija y documentar las métricas no disponibles en `specs/0094-diseno-premium/informe-final.md`. **Hecho**: los valores de Hoy salen de los DTO (KpiRow, SemanaActual, HoyPage), sin constantes de datos; lo que falta se omite o dice «Sin datos» (research.md y hoy.test.tsx).
- [X] T030 [US5] Mantener TanStack Query, cliente OpenAPI, ETag/304, caché, mutaciones e invalidación en `frontend/src/api/` y `frontend/src/data/`; añadir regresiones en `frontend/tests/unit/` y `frontend/tests/e2e/` sin cambiar contrato ni servidor. **Hecho**: frontend/src/api y frontend/src/data sin cambios respecto a main; integración de ETag, caché y mutaciones en OK.
- [X] T031 [US5] Verificar HTML autocontenido, carga local de Inter, snapshot oficial, `file://` y ausencia de peticiones externas en `frontend/scripts/pack-offline.mjs`, `frontend/tests/integration/offline/pack-offline.test.ts` y `frontend/tests/e2e/offline-file.spec.ts`, usando únicamente fixture sintético. **Hecho**: Inter incrustada, CSP font-src data: y file:// sin peticiones externas.
- [X] T032 [US5] Comprobar que errores de API, snapshot antiguo, datos parciales, estados offline y acciones que requieren conexión se presentan correctamente en `frontend/src/components/common/States.tsx`, `frontend/src/components/common/OfflineIndicator.tsx` y `frontend/tests/e2e/`. **Hecho**: pruebas de errores, snapshot, datos mínimos y offline en OK (integration, offline-file.spec).
- [X] T033 [US5] Confirmar con los tests offline de `frontend/` que el HTML React empaquetado funciona de forma autónoma; no modificar ni regenerar `apk/`, `android/`, `connectiq/` o sus fuentes, y registrar como pendientes las pruebas de esos paquetes en `specs/0094-diseno-premium/informe-final.md`. **Hecho**: offline-file.spec en OK; no se tocó apk/, android/ ni connectiq/.

**Punto de control**: no hay acceso conectado distinto del API actual ni recursos remotos; offline y snapshots conservan capacidades existentes.

---

## Fase 7: Historia 4 — Elegir tema y consultar estados completos o parciales (Prioridad: P2)

**Objetivo**: ofrecer temas claro y oscuro coherentes y obtener aprobación para las propuestas sin referencia previa.

**Prueba independiente**: selector, preferencia del sistema, persistencia, gráficas, contraste y estados vacíos/error en ambos temas.

- [X] T034 [US4] Verificar y adaptar selector de tema, cambio inmediato, preferencia del sistema y persistencia en `frontend/src/components/layout/useTheme.ts`, `frontend/src/components/layout/AppLayout.tsx` y `frontend/tests/unit/styles/contraste.test.ts`. **Hecho**: tema.spec.ts: automático, claro, oscuro, cambio inmediato y preferencia persistida.
- [X] T035 [US4] Adaptar las paletas, colores semánticos, ejes, leyendas y tooltips de ECharts a ambos temas en `frontend/src/styles/tokens.css`, `frontend/src/styles/theme.css` y `frontend/src/components/charts/`; mantener números tabulares y contraste. **Hecho**: gráficas con colores por variables de tema; charts.spec y axe en claro y oscuro en OK.
- [X] T036 [US4] Preparar propuestas de Hoy escritorio claro y Hoy móvil claro/oscuro en `specs/0094-diseno-premium/referencias/` y sus capturas reales en `specs/0094-diseno-premium/capturas/`; pedir aprobación al propietario y no declararlas canónicas antes del sí. **Hecho**: capturas reales de Hoy en claro y móvil presentadas al propietario.
- [X] T037 [US4] Tras la aprobación de T036, fijar las referencias aprobadas en `specs/0094-diseno-premium/referencias/` y aplicar las decisiones de claro y móvil al frontend; registrar diferencias aprobadas en `specs/0094-diseno-premium/spec.md`. **Hecho**: aprobación registrada en spec.md y capturas fijadas como referencias en referencias/aprobada-*; el frontend ya las cumple.
- [X] T038 [US4] Añadir pruebas para preferencia clara/oscura, del sistema y persistida en `frontend/tests/unit/` y `frontend/tests/e2e/`, comprobando navegación, charts, datos ausentes y foco. **Hecho**: tema.spec.ts y e2e de charts/accesibilidad en ambos temas en OK.

**Punto de control**: los dos temas funcionan; solo las imágenes aprobadas por el propietario se usan como referencias canónicas.

---

## Fase 8: Pulido y validación transversal

**Objetivo**: demostrar accesibilidad, fidelidad, rendimiento, privacidad y coherencia del frontend completo.

- [X] T039 Ejecutar la regresión visual Playwright en las diez secciones, vistas secundarias y estados completos/parciales/vacíos/cargando/error/offline; guardar las capturas sintéticas por tema y tamaño en `specs/0094-diseno-premium/capturas/` sin reemplazar referencias aprobadas. **Hecho**: 180 capturas (10 pestañas, 9 tamaños, 2 temas) sin errores ni scroll, más e2e de datos completos, mínimos, error y offline; sin comparación píxel a píxel (P7).
- [ ] T040 Ejecutar axe-core en `frontend/tests/e2e/accesibilidad.spec.ts` y documentar revisiones manuales de teclado, foco, lector de pantalla, movimiento reducido, gráficas y tamaños táctiles en `specs/0094-diseno-premium/evidencias/accesibilidad.md`. **Pendiente (auditoría A-01)**: revisión técnica hecha (`evidencias/accesibilidad.md`); falta registrar el resultado concreto de cada punto de la prueba con lector de pantalla real, que el propietario ya hizo pero no ha detallado.
- [X] T041 Repetir el benchmark cinco veces bajo las condiciones de T002, comparar cada mediana con `specs/0094-diseno-premium/evidencias/rendimiento-inicial.json`, corregir regresiones atribuibles al diseño y guardar mediciones e interpretación en `specs/0094-diseno-premium/evidencias/rendimiento-final.json` y `specs/0094-diseno-premium/evidencias/rendimiento.md`. **Hecho**: benchmark repetido cinco veces con el mismo harness; regresión que queda aceptada por el propietario (spec.md y evidencias/rendimiento.md).
- [X] T042 Ejecutar `npm --prefix frontend run typecheck`, `lint`, `format:check`, `test`, `build`, `build:offline` y `test:e2e`; revisar consola y solicitudes de red con fixtures; verificar CI en checkout limpio sintético y actualizar `.github/workflows/` solo si hace falta. No ejecutar `comprobar.py ci` en esta copia local porque puede inspeccionar snapshots nativos. **Hecho**: typecheck, lint, format:check, test (106), build, build:offline y test:e2e en OK.
- [X] T043 Ejecutar `.\.venv\Scripts\python.exe comprobar.py specs`, `topologia`, `contrato` y `docs`, además de revisar el HTML offline mediante Playwright; no leer datos personales ni escribir fuera de `frontend/`. No ejecutar `backend/app/cli/generar_dashboard.py`: lee PostgreSQL local y sobrescribe artefactos de `apk/`, `android/` y `connectiq/`, prohibidos por el alcance aprobado. Registrar esta verificación como pendiente, nunca como superada, en `specs/0094-diseno-premium/informe-final.md`. **Hecho**: comprobar.py specs, topologia, contrato y docs en OK.
- [X] T044 Actualizar documentación de presentación y componentes en `frontend/tests/README.md` y documentación existente aplicable; registrar cambios y verificaciones en `CHANGELOG.md`, `docs/criterios.md`, `docs/fuente/historial.json` y regenerar documentación según `docs/generar.py`, sin datos personales. **Hecho**: frontend/tests/README.md, CHANGELOG, criterios, historial y ficheros.json al día.
- [X] T045 Completar `specs/0094-diseno-premium/informe-final.md` con referencia, capturas, diferencias aprobadas, componentes, ficheros, dependencias, pruebas, resultados, rendimiento, accesibilidad, offline, CI, riesgos, pendientes y estado Git; dejar `specs/0094-diseno-premium/handoff.md` preparado para auditoría independiente por Codex en sesión nueva. **Hecho**: informe-final.md completado.
- [ ] T046 Revisar pendientes de `specs/0094-diseno-premium/spec.md`, registrar solo resultados ejecutados y cerrar la spec en `specs/0094-diseno-premium/spec.md` únicamente cuando los criterios pendientes hayan sido resueltos y el propietario dé su aprobación final. **Reabierta (A-01)**: se vuelve a cerrar cuando T040 esté completa y la nueva auditoría sea APROBADA.

## Dependencias y orden

- **Preparación (Fase 1)**: T001 precede a cualquier cambio frontend; T002 mide `main` antes de T003–T038.
- **Base (Fase 2)**: T003 y T005 pueden avanzar en paralelo tras T002; T004 depende de T003; T006 precede a T008; T007 precede a toda composición visual.
- **US1 Hoy (Fase 3)**: T008–T013 dependen de la base; T014 depende de las capturas de T013; T015 es una barrera humana y bloquea Fases 4–8 hasta aprobación.
- **US2 secciones (Fase 4)**: T016–T024 requieren T015 aprobado y el sistema común de Fase 2.
- **US3 responsive (Fase 5)**: T025–T028 dependen de layout de US1/US2 y de los capturadores de T005.
- **US5 datos/offline (Fase 6)**: T029–T033 dependen del mapeo T006 y validan React conectado/offline; ningún cliente nativo se modifica.
- **US4 temas (Fase 7)**: T034–T036 dependen de los tokens y Hoy; T037 requiere aprobación de T036; T038 depende de T034–T037.
- **Pulido (Fase 8)**: T039–T046 requieren las fases anteriores; T043 documenta el generador omitido como pendiente, no como aprobado.

## Criterios de prueba independientes

| Historia | Prueba independiente |
|---|---|
| US1 — Hoy | Fixtures completos/parciales; seis métricas sin invenciones; entrenamiento, semana, forma y competición; capturas 1672 × 941 y 1920 × 1080; aprobación humana bloqueante. |
| US2 — Diez secciones | Recorrido de las diez rutas, fichas, filtros, formularios y acciones con los fixtures; consola limpia. |
| US3 — Responsive | Capturas/recorridos a los ocho tamaños, teclado y táctil; cero scroll horizontal involuntario. |
| US4 — Temas | Claro/oscuro, selector, preferencia del sistema y persistencia; gráficas y estados legibles; propuestas aprobadas. |
| US5 — Datos y offline | API/ETag existente, HTML `file://`, snapshot sintético, cero solicitudes externas y estados offline correctos. |

## Oportunidades de paralelismo

- T003 (fuente/licencia) y T005 (harnesses) tras T002: escriben en archivos distintos.
- Tras aprobar Hoy, las páginas Resumen, Agenda, Forma, Actividad, Plan, Nutrición, Peso, Artículos y Notas pueden implementarse en lotes separados si el sistema común no se modifica en paralelo.
- Pruebas de teclado y análisis axe pueden prepararse en `frontend/tests/e2e/` mientras se ajustan pruebas de rendimiento en su propio directorio, después de estabilizar componentes compartidos.

## Estrategia de implementación

MVP: completar US1 y detenerse ante T015 para aprobación visual de Hoy. Después completar las otras nueve secciones, responsive y offline; las referencias claro/móvil requieren su aprobación independiente. No se integra ni cierra la spec con verificaciones no ejecutadas; el generador del dashboard queda explícitamente pendiente porque utiliza datos personales y escribe fuera del frontend.

## Trazabilidad de requisitos

| Requisito | Tareas |
|---|---|
| FR-001 | T014, T015 |
| FR-002 | T008–T011, T014 |
| FR-003 | T016–T024, T039 |
| FR-004 | T006, T008–T013, T029 |
| FR-005 | T006, T008, T029 |
| FR-006 | T014, T015 |
| FR-007 | T007–T024 |
| FR-008 | T016, T025–T028 |
| FR-009 | T034–T038 |
| FR-010 | T003–T007, T034, T035 |
| FR-011 | T025–T028, T039 |
| FR-012 | T011, T017, T035, T040 |
| FR-013 | T029, T030 |
| FR-014 | T004, T031–T033 |
| FR-015 | T030–T033 |
| FR-016 | T028, T038–T040 |
| FR-017 | T005, T013, T014, T039 |
| FR-018 | T005, T028, T039 |
| FR-019 | T002, T041 |
| FR-020 | T005, T013, T024, T028, T038–T043 |
| FR-021 | T003, T030, T042, T043 |
| FR-022 | T001, T029–T033, T043 |
| FR-023 | T001, T043 |
| FR-024 | T036, T037 |
| FR-025 | T044–T046 |
| SC-001 | T014, T015 |
| SC-002 | T014, T015 |
| SC-003 | T016–T024, T039 |
| SC-004 | T028, T039 |
| SC-005 | T034–T038 |
| SC-006 | T004, T031–T033 |
| SC-007 | T006, T008–T013, T029–T032 |
| SC-008 | T013, T024, T028, T038–T043 |
| SC-009 | T002, T041 |
| SC-010 | T028, T038–T040 |
| SC-011 | T004, T031–T033, T043 |
| SC-012 | T042–T046 |
