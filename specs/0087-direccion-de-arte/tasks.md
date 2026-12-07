# Tareas: Dirección de arte del dashboard

**Entrada**: documentos de diseño de `specs/0087-direccion-de-arte/`

**Requisitos previos**: `plan.md`, `spec.md`, `research.md` y `quickstart.md`.

**Pruebas**: comprobaciones de `comprobar_navegador.js`, `comprobar.py coherencia`, `comprobar.py specs`, generación sin sincronizar y revisión visual en escritorio y 375 px.

## Fase 1: Preparación

**Objetivo**: fijar inventario visual y la matriz de medición sin tocar datos ni producción.

- [X] T001 Revisar los estilos del bloque `<style>` de `build_dashboard.py` y documentar sus dos `:root`, definiciones de tema oscuro y puntos de color/tipografía que deben migrarse.
- [X] T002 [P] Revisar `ui/mobile.css`, `ui/mobile.js`, `ui/forma.js`, `ui/peso.js`, `ui/actividad.js`, `ui/tipos.js`, `ui/plan.js` y `ui/nutricion.js` y registrar renderizadores afectados.
- [X] T003 [P] Definir en `comprobar_navegador.js` la matriz de pestañas, temas y anchos que medirá SC-001 sin guardar textos ni valores del usuario.

---

## Fase 2: Base (bloquea las historias)

**Objetivo**: disponer de tokens, funciones de medición y reglas compartidas antes de modificar las pestañas.

- [X] T004 Crear en el bloque `<style>` de `build_dashboard.py` el único juego de tokens claro/oscuro para color semántico, tipografía, espaciado de 4 px, tres radios y dos sombras (FR-011, SC-003).
- [X] T005 [P] Centralizar en `ui/tipos.js` el diccionario de nombres de actividad en español con mayúscula inicial (FR-014, SC-010).
- [X] T006 [P] Definir en `ui/mobile.css` la pila de fuentes del sistema aprobada y las reglas de texto tabular para métricas y tablas (FR-002, FR-003).
- [X] T007 Añadir a `comprobar_navegador.js` las mediciones de contraste AA, tamaño mínimo, zonas táctiles, elementos fijos, scroll interior y desbordamiento horizontal (FR-001, FR-002, FR-009, FR-017, FR-020).

**Punto de control**: tokens y mediciones están disponibles; no hay cambios de contenido.

---

## Fase 3: Historia 1 - Leer sin esfuerzo (Prioridad: P1)

**Objetivo**: cumplir contraste, tipografía y lectura en claro y oscuro.

**Prueba independiente**: matriz automática en las diez pestañas, dos temas y dos anchos, sin textos por debajo de 12 px ni contraste inferior a AA.

- [X] T008 [US1] Migrar botones, chips, etiquetas, textos de filas, ejes y leyendas de `build_dashboard.py` a los tokens semánticos con contraste mínimo 4,5:1 (FR-001, SC-001).
- [X] T009 [US1] Ajustar reglas tipográficas en `build_dashboard.py` y `ui/mobile.css` a seis tamaños como máximo, tres pesos como máximo y mínimo 12 px (FR-002, SC-002).
- [X] T010 [US1] Aplicar la pila de fuentes del sistema y cifras tabulares en las métricas y tablas de `build_dashboard.py` y `ui/mobile.css` (FR-003).
- [X] T011 [US1] Ejecutar la matriz de `comprobar_navegador.js` y documentar resultados agregados en `specs/0087-direccion-de-arte/quickstart.md`, sin registrar textos o valores personales (SC-001, SC-002).

**Punto de control**: Historia 1 verificable en escritorio y 375 px, claro y oscuro.

---

## Fase 4: Historia 2 - Gráficos que dicen la verdad (Prioridad: P1)

**Objetivo**: corregir escalas, ejes, atípicos, fechas y accesibilidad de gráficos.

**Prueba independiente**: revisar Peso y Forma con datos ficticios y comprobar que las escalas y fechas son honestas.

- [X] T012 [US2] Separar o rotular las escalas de los gráficos de peso y composición en `ui/peso.js` sin cambiar magnitudes ni cálculos (FR-004, SC-004).
- [X] T013 [US2] Corregir en `ui/forma.js` los dominios plausibles, atípicos señalados y fechas proporcionales del ritmo, FC y eficiencia (FR-005, FR-006, SC-004).
- [X] T014 [US2] Aplicar reglas comunes de ejes, series, leyendas y descripciones accesibles en `ui/forma.js`, `ui/peso.js`, `ui/actividad.js` y `ui/nutricion.js` (FR-007, SC-004).
- [X] T015 [US2] Verificar con `comprobar_navegador.js` que ningún gráfico tiene doble escala sin rotular, eje engañoso o texto menor de 12 px (FR-004–FR-007).

**Punto de control**: los gráficos no exageran ni ocultan tendencias.

---

## Fase 5: Historia 3 - Moverse por el móvil con un toque (Prioridad: P1)

**Objetivo**: navegación móvil visible, rápida y contenida.

**Prueba independiente**: a 375 px cambiar a Hoy, Agenda, Plan y Resumen con un toque y comprobar cabecera, filtros y elementos fijos.

- [X] T016 [US3] Sustituir la hamburguesa móvil por barra inferior con Hoy, Agenda, Plan, Resumen y Más en `ui/mobile.css`, `ui/mobile.js` y `build_dashboard.py` (FR-008, SC-005).
- [X] T017 [US3] Mostrar el nombre de la pestaña activa y conservar la barra superior en escritorio sin cambiar rutas ni datos (FR-008, FR-020).
- [X] T018 [US3] Hacer opacas y contenidas las cabeceras y filtros fijos de Actividad, limitándolos al 15 % de la altura de 375 px (FR-009, SC-006).
- [X] T019 [US3] Verificar que la barra inferior y el botón de sincronización no tapan contenido y que las zonas táctiles alcanzan 44 × 44 px (FR-020, SC-009).

**Punto de control**: navegación P1 completa sin scroll horizontal ni pérdida de contexto.

---

## Fase 6: Historia 4 - Un lenguaje visual único (Prioridad: P2)

**Objetivo**: tokens, colores semánticos, iconos y nombres coherentes.

**Prueba independiente**: comparar tarjetas, gráficos, filtros y calendarios en todas las pestañas y ambos temas.

- [X] T020 [US4] Migrar colores de estado, tipo de actividad y acento en `build_dashboard.py` y `ui/*.js` a las tres familias semánticas (FR-012, SC-003).
- [X] T021 [US4] Sustituir emojis de interfaz por iconos SVG monocromo accesibles en `build_dashboard.py` y los módulos `ui/*.js` (FR-013, SC-010).
- [X] T022 [US4] Aplicar el diccionario de `ui/tipos.js` a filtros, listas, gráficos y calendarios de `ui/actividad.js`, `ui/plan.js` y `ui/nutricion.js` (FR-014, SC-010).
- [X] T023 [US4] Extraer lógica común de presentación a `ui/*.js` sin acceso al DOM cuando corresponda y conservar la paridad del HTML Cordova (FR-011, FR-021).

---

## Fase 7: Historia 5 - Menos texto, mejor ordenado (Prioridad: P2)

**Objetivo**: eliminar repeticiones, priorizar el día, plegar consulta y resolver tablas/estados.

**Prueba independiente**: revisar Hoy, Resumen, Agenda, Plan, Nutrición, Forma y Peso a 375 px.

- [X] T024 [US5] Eliminar repeticiones de sesión, alertas y métricas en `build_dashboard.py`, `ui/plan.js` y módulos afectados sin cambiar datos (FR-015, SC-011).
- [X] T025 [US5] Ordenar contenido del día, plegar secciones de consulta, destacar bloque actual y métrica protagonista en `ui/plan.js` y `build_dashboard.py` (FR-016, FR-019, SC-008).
- [X] T026 [US5] Convertir tablas de `ui/plan.js`, `ui/nutricion.js` y `ui/peso.js` en filas-tarjeta o detalles desplegables sin scroll horizontal ni vertical interior (FR-017, SC-007).
- [X] T027 [US5] Crear el componente común de estado vacío, sin conexión y error en `build_dashboard.py` y módulos que lo consumen, con acciones solo resolutivas (FR-018).
- [X] T028 [US5] Actualizar `android/paridad.json` solo si se retira o fusiona contenido visible por T024–T027; no modificar Kotlin/Compose (FR-021). Sin cambios: ninguna tarjeta (`<h2>`) se retira ni se fusiona; solo filas y textos repetidos. `comprobar.py android` en OK.

---

## Fase 8: Historia 6 - Acabado (Prioridad: P3)

**Objetivo**: estabilizar composición, controles y detalles finales.

**Prueba independiente**: revisión visual completa en las diez pestañas, escritorio y 375 px, con consola limpia.

- [X] T029 [US6] Reservar el espacio de la barra de desplazamiento y corregir saltos de cabecera en `ui/mobile.css` (FR-020).
- [X] T030 [US6] Ajustar rejillas y tarjetas para eliminar huecos sin introducir radios, sombras o tamaños fuera de tokens en `build_dashboard.py` (FR-011, SC-003).
- [X] T031 [US6] Hacer accesible el selector de tema con sus tres nombres y estado anunciado en `build_dashboard.py` y `ui/mobile.js` (FR-010).
- [X] T032 [US6] Revisar calendarios, leyendas, textos largos, pie y descargos en `ui/plan.js`, `ui/nutricion.js` y `build_dashboard.py` (SC-009, SC-012). Resuelve 0087/P8 (decimales con coma en los km del plan).

---

## Fase 9: Registro y cierre

**Objetivo**: verificación completa, documentación y cierre SDD.

- [X] T033 Ejecutar `comprobar.py coherencia`, `comprobar.py specs` y las comprobaciones aplicables; registrar resultados reales.
- [X] T034 Regenerar el dashboard con `build_dashboard.py`, sin sincronizar Garmin, y revisar consola y navegador en escritorio y 375 px.
- [X] T035 Actualizar `ARQUITECTURA.md`, `CHANGELOG.md` y `docs/criterios.md` con los FR/SC 0087 y ficheros realmente modificados.
- [X] T036 Ejecutar `python docs/generar.py` y actualizar `docs/fuente/historial.json` si la documentación del cambio lo requiere.
- [X] T037 Revisar pendientes P1–P3 de `spec.md`, cerrar solo los resueltos y dejar la app nativa y la integración CI como pendientes explícitos.
- [X] T038 Cambiar el estado de `spec.md` a `cerrada` y registrar el cierre tras verificar todas las tareas.

---

## Dependencias y orden

- Preparación: T001–T003.
- Base: T004–T007.
- P1: US1 (T008–T011) → US2 (T012–T015) → US3 (T016–T019).
- P2: US4 (T020–T023) → US5 (T024–T028).
- P3: US6 (T029–T032).
- Registro y cierre: T033–T038 después de todas las historias.

## Paralelización

- T002 y T003 pueden ejecutarse en paralelo.
- T005 y T006 pueden ejecutarse en paralelo tras T004.
- T012 y T013 pueden ejecutarse en paralelo en módulos distintos.
- T020–T022 pueden repartirse por fichero, sin marcar dos tareas paralelas sobre el mismo fichero.

## Estrategia de implementación

Entregar primero el MVP P1 (legibilidad, gráficos y navegación), después P2 (sistema visual y contenido) y finalmente P3 (acabado). Cada fase debe pasar sus comprobaciones antes de iniciar la siguiente; Claude Code implementa y verifica tarea a tarea, sin alterar requisitos aprobados.
