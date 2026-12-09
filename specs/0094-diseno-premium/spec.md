# Especificación: Rediseño visual premium de Garmin-Claude

**Carpeta**: `specs/0094-diseno-premium/`

**Creada**: 2026-12-09

**Estado**: cerrada

**Petición**: transformar la interfaz de Garmin-Claude en una aplicación deportiva premium, con máxima fidelidad a la referencia visual aprobada, conservando la arquitectura y todas las capacidades existentes.

<!--
  La referencia canónica es referencias/hoy-escritorio-oscuro.png, adjunta y confirmada por el propietario el 2026-12-09.
  Sin aprobación del propietario a esta spec y a su plan no se implementa.
  Codex especifica y planifica; Claude Code implementa y verifica.
-->

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Consultar Hoy con la referencia visual aprobada (Prioridad: P1)

La persona abre Garmin-Claude y ve Hoy con la misma composición, densidad, jerarquía, colores, proporciones e iconografía de la imagen `referencias/hoy-escritorio-oscuro.png`. Las métricas, sesiones, evolución y competición se muestran solo si existen en los datos conectados o en el snapshot oficial. La persona puede entender de un vistazo su estado y el entrenamiento del día.

**Por qué esta prioridad**: Hoy es la vista de uso diario y la imagen es el patrón vinculante para el rediseño completo.

**Prueba independiente**: ejecutar la aplicación con fixtures deterministas, capturar Hoy a 1672 × 941 y 1920 × 1080 y presentar referencia y captura real juntas para revisión humana del propietario.

**Escenarios de aceptación**:

1. **Dado** un conjunto sintético completo, **cuando** se abre Hoy en escritorio, **entonces** la composición reproduce la referencia en menú, cabecera, seis indicadores, entrenamiento, semana, forma y próxima competición.
2. **Dado** que falta una métrica, **cuando** se muestra su tarjeta, **entonces** la interfaz informa que el dato no está disponible y no inventa valor, tendencia ni recomendación.
3. **Dado** que la implementación de Hoy está lista, **cuando** se presenta la captura real, **entonces** el propietario puede compararla con la referencia antes de extender el lenguaje visual a las demás pantallas.

---

### Historia 2 - Usar las diez secciones con una identidad común (Prioridad: P1)

La persona navega por Hoy, Resumen, Agenda, Forma, Actividad, Plan, Nutrición, Peso, Artículos y Notas y reconoce un único producto. Cada vista conserva sus controles y datos actuales, con jerarquía, componentes, navegación y estados visuales coherentes.

**Por qué esta prioridad**: la aplicación debe mantener toda su utilidad diaria y dejar atrás la apariencia inconsistente o genérica.

**Prueba independiente**: recorrer las diez secciones y sus fichas, formularios, tablas, diálogos y estados con fixtures sintéticos en navegador.

**Escenarios de aceptación**:

1. **Dado** que existe una capacidad en la interfaz actual, **cuando** se aplica el rediseño, **entonces** sigue accesible y conserva el resultado funcional.
2. **Dado** que se cambia de sección, **cuando** la navegación termina, **entonces** el destino, el foco y el estado activo se identifican con claridad y funcionan con teclado.

---

### Historia 3 - Usar la interfaz en escritorio, tablet y móvil (Prioridad: P1)

La persona puede consultar y operar la aplicación en los tamaños de pantalla admitidos. En móvil dispone de navegación compacta y controles táctiles; las gráficas, calendarios, formularios y tablas siguen siendo legibles y utilizables.

**Por qué esta prioridad**: una aplicación deportiva de uso diario debe funcionar igual de bien fuera del escritorio.

**Prueba independiente**: capturas y recorridos responsive deterministas en las resoluciones acordadas, sin desplazamiento horizontal involuntario.

**Escenarios de aceptación**:

1. **Dado** un ancho entre 360 y 1920 píxeles, **cuando** se recorre una vista, **entonces** no aparece scroll horizontal involuntario ni se ocultan acciones esenciales.
2. **Dado** un móvil, **cuando** se navega, **entonces** Hoy, Agenda, Actividad, Forma y Más están disponibles mediante navegación táctil clara.

---

### Historia 4 - Elegir tema y consultar estados completos o parciales (Prioridad: P2)

La persona puede elegir tema claro u oscuro, respetar la preferencia del sistema y volver a su tema preferido. Los datos parciales, vacíos, la carga, los errores y el estado offline se comunican con claridad.

**Por qué esta prioridad**: el producto debe ofrecer una experiencia legible y de calidad equivalente en ambos temas y ante condiciones reales de los datos.

**Prueba independiente**: recorrer estados deterministas en ambos temas, comprobar persistencia compatible y revisar contraste y foco.

**Escenarios de aceptación**:

1. **Dado** un tema seleccionado, **cuando** se cambia de sección o se vuelve a abrir la aplicación, **entonces** la selección se mantiene según la preferencia guardada.
2. **Dado** un error de API o un snapshot antiguo, **cuando** se abre una vista, **entonces** se informa el estado y se conserva la información disponible sin presentar datos como actuales.

---

### Historia 5 - Mantener datos, privacidad y salidas conectadas y offline (Prioridad: P1)

La persona conserva el dashboard React conectado y puede abrir su HTML autocontenido mediante `file://`, usando únicamente los datos incluidos en el snapshot o fixture. Los paquetes existentes de Cordova, Android y Connect IQ quedan intactos; esta spec no los actualiza ni los valida.

**Por qué esta prioridad**: la renovación estética no puede romper la única fuente de datos ni las salidas existentes.

**Prueba independiente**: fixtures sintéticos; pruebas de contrato y privacidad aplicables a frontend; apertura del HTML React mediante `file://` sin red ni backend. Los paquetes y comprobaciones de Cordova, Android y Connect IQ quedan fuera del alcance y se informan como pendientes.

**Escenarios de aceptación**:

1. **Dado** un dashboard conectado, **cuando** muestra un dato persistido, **entonces** procede de FastAPI y respeta caché, ETag, errores y mutaciones existentes.
2. **Dado** el HTML autocontenido de React, **cuando** se abre mediante `file://`, **entonces** todos los recursos necesarios están incluidos localmente y no se solicita ningún recurso externo.
3. **Dado** que no existe un dato en el contrato o snapshot, **cuando** se presenta una tarjeta o gráfico, **entonces** se muestra un estado ausente explícito, sin cálculo deportivo nuevo en el navegador.

### Casos límite

- Backend o PostgreSQL local no disponible; snapshot desactualizado o incompleto.
- Datos ausentes, fechas con huecos, semana sin sesión y competición no configurada.
- Texto largo, tabla ancha, diálogo, error de validación y estado de carga.
- Preferencia de tema del sistema, modo de alto contraste disponible y movimiento reducido.
- Vista a 360 px, orientación tablet, teclado, lector de pantalla y ampliación de texto.
- Métrica que aparece en la imagen pero no existe en FastAPI o en el snapshot.
- Captura visual cuando fuentes, gráficas o animaciones todavía no están estabilizadas.

## Clarificaciones

### Sesión 2026-12-09

- Q: ¿Se actualizarán visualmente en esta spec las pantallas Android nativas que duplican tarjetas, para cumplir la paridad exigida por la constitución? → A: No. Los cambios de producto quedan limitados al frontend; Android, Connect IQ y los demás clientes nativos no se modificarán. Para permitir este alcance, la spec propone una excepción limitada al principio VI de la constitución: los rediseños puramente visuales del frontend podrán dejar intactos los clientes nativos si conservan sus funciones y datos actuales.
- Q: ¿Apruebas que la spec 0094 omita regenerar el dashboard cuando el generador lee PostgreSQL local y escribe fuera de `frontend/`? → A: Sí. La frontend y su salida offline se validan con fixtures sintéticos; la regeneración y las verificaciones que lean datos locales o escriban fuera de `frontend/` se registran como pendientes, sin ejecutarlas.

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: La referencia visual canónica DEBE ser `referencias/hoy-escritorio-oscuro.png`, conservada sin sustituciones y versionada junto con esta especificación. La imagen será un criterio de aceptación estética, nunca un fondo de la interfaz.
- **FR-002**: La pantalla Hoy DEBE reproducir la composición y proporciones de la referencia en escritorio, incluidos menú lateral, cabecera, indicadores, entrenamiento del día, semana, gráfica de forma y próxima competición. Sus controles se construirán con la interfaz real.
- **FR-003**: El rediseño DEBE conservar las diez secciones, sus capacidades, fichas, formularios, filtros, ordenación, gráficos, diálogos, estados de carga, error, vacío y offline que ofrece el producto al comenzar esta spec.
- **FR-004**: Los indicadores de Hoy DEBEN usar valores, unidades, tendencias, recomendaciones, sesiones y estados que existan en FastAPI o en el snapshot oficial. No se inventarán métricas, históricos, algoritmos, objetivos ni estados de conexión.
- **FR-005**: Cuando una métrica requerida por la referencia no tenga dato disponible, la interfaz DEBE mostrar una ausencia comprensible. Una brecha de contrato o de snapshot se documentará y requerirá aprobación del propietario antes de cambiar su capacidad o contrato.
- **FR-006**: El propietario DEBE revisar las capturas reales de Hoy junto a la referencia y aprobarlas antes de extender el nuevo diseño a las demás pantallas. La implementación global DEBE detenerse hasta recibir esa aprobación visual.
- **FR-007**: El lenguaje visual DEBE conservar la marca Garmin-Claude y organizar con densidad legible la información de todas las secciones, sin aspecto de panel administrativo genérico, espacios vacíos injustificados ni elementos decorativos que distraigan.
- **FR-008**: La navegación DEBE exponer las diez secciones con estado activo, hover, foco visible y acceso por teclado. En móvil DEBE ofrecer Hoy, Agenda, Actividad, Forma y Más, desde donde se accede al resto.
- **FR-009**: La interfaz DEBE ofrecer tema claro y oscuro, cambio inmediato, preferencia del sistema y persistencia local compatible. Ambos temas DEBEN mantener jerarquía, estados y contraste legibles; el oscuro priorizará la fidelidad a la referencia.
- **FR-010**: Colores, tipografía, escalas, espaciados, bordes, radios, sombras, breakpoints, iconos, gráficas y estados interactivos DEBEN seguir un sistema común y tokens centralizados. La tipografía local, su licencia y sus recursos offline se conservarán en el paquete.
- **FR-011**: Las vistas DEBEN adaptarse a escritorio, tablet y móvil sin scroll horizontal involuntario, manteniendo legibles gráficas, calendarios, formularios, tablas, diálogos y objetivos táctiles.
- **FR-012**: Las gráficas deportivas DEBEN conservar sus datos y significado y presentar ejes, unidades, leyendas, tooltips, fechas, estados ausentes y alternativas accesibles coherentes en ambos temas. No se añadirán cálculos deportivos en la interfaz.
- **FR-013**: El rediseño DEBE conservar la API FastAPI existente como única fuente de datos conectados, incluidos TanStack Query, ETag/304, caché, invalidación, mutaciones, validaciones y manejo de errores. No se añadirá otra API, backend, frontend ni servicio de datos.
- **FR-014**: El frontend React DEBE producir un dashboard HTML autocontenido que funcione sin Internet, CDN, fuentes, iconos o servicios remotos. No se modificarán ni regenerarán los paquetes de Cordova, Android y Connect IQ ni sus snapshots en esta spec; sus capacidades actuales quedan intactas y fuera de las verificaciones de aceptación.
- **FR-015**: Las operaciones offline DEBEN respetar las capacidades actuales del snapshot; no se habilitarán escrituras ni comparaciones que requieran conexión y no se expondrán datos distintos de los incluidos oficialmente.
- **FR-016**: La experiencia DEBE cumplir como objetivo WCAG 2.2 AA: contraste, teclado, foco, nombres accesibles, diálogos, formularios, tablas, tooltips, gráficas, movimiento reducido, lector de pantalla y tamaño táctil. Axe-core complementará, pero no sustituirá, la revisión manual.
- **FR-017**: Las capturas automatizadas DEBEN usar exclusivamente fixtures deterministas, estabilizar fuentes y gráficas, controlar animaciones y distinguir las referencias conceptuales de las capturas reales.
- **FR-018**: La validación visual DEBE cubrir las diez secciones, vistas secundarias y estados relevantes en 1920 × 1080, 1440 × 900, 1280 × 800, 1024 × 768, 768 × 1024, 390 × 844, 375 × 812 y 360 × 800, en tema claro y oscuro.
- **FR-019**: Antes y después del rediseño se DEBEN registrar mediciones comparables de carga, cambio de sección, gráficas, filtrado, tamaño de recursos y memoria, con fixtures sintéticos, equipo, navegador y condiciones documentados. No se aceptará una regresión frente al estado de `main` sin aprobación expresa y justificación.
- **FR-020**: La validación DEBE incluir consola y red del navegador, regresión visual automatizada, Playwright, axe-core, Vitest, TypeScript strict, ESLint, Prettier, compilación, offline, OpenAPI, comprobaciones Python y CI aplicables; los resultados no ejecutados quedarán pendientes. En esta spec no se ejecutará `backend/app/cli/generar_dashboard.py` ni una verificación que lea datos personales locales o escriba fuera de `frontend/`; se validarán React y la salida offline con fixtures sintéticos y se informará la regeneración como pendiente.
- **FR-021**: El cambio NO DEBE introducir dependencias visuales redundantes, alterar algoritmos deportivos, modificar el plan, escribir en Garmin ni debilitar pruebas o privacidad.
- **FR-022**: La arquitectura existente y sus límites DEBEN mantenerse: un frontend React, FastAPI local como único backend, PostgreSQL local como única base, acceso conectado por `/api/v1/`, salida offline por snapshots y los consumidores Cordova, Android y Connect IQ vigentes.
- **FR-023**: Los cambios de código de producto de esta spec DEBEN limitarse a `frontend/`. No se modificarán Android, Connect IQ, proyectos nativos, backend ni lógica deportiva. Se conservará su estado funcional actual; las comprobaciones que requieran leer datos locales o escribir fuera de `frontend/` se informarán como pendientes. El propietario aprueba excepciones limitadas a los principios VI y VII de la constitución: «Los cambios puramente visuales limitados al frontend React pueden dejar intacta la presentación de los clientes nativos cuando mantienen sus funciones, tarjetas y datos actuales» y «En la spec 0094, si el alcance aprobado limita los cambios a `frontend/` y la regeneración lee PostgreSQL local o escribe artefactos fuera de ese límite, no se ejecuta; se valida React y su salida offline con fixtures sintéticos y se registra la regeneración como pendiente».
- **FR-024**: Las propuestas de Hoy en tema claro y en móvil DEBEN presentarse como propuestas nuevas, claramente diferenciadas de la referencia aprobada, y requerir aprobación humana antes de usarse como referencias canónicas.
- **FR-025**: Al completar la implementación aprobada, la documentación afectada y el informe final DEBEN enumerar capturas, diferencias aprobadas, componentes, ficheros, dependencias, pruebas, rendimiento, accesibilidad, estado offline, CI, riesgos, pendientes y estado Git.

### Datos implicados

- **Indicadores, actividad, recuperación, sueño y carga**: DTOs y vistas actuales de FastAPI o snapshot; solo se mostrarán campos disponibles.
- **Plan, sesión y semana**: plan vigente servido por el backend. La presentación no cambiará sesiones, ritmos, fechas ni objetivos.
- **Competición y progreso**: datos configurados existentes; no se generarán predicciones ni objetivos sustitutos.
- **Fixtures visuales**: datos sintéticos deterministas, sin identidad ni valores personales reales.
- **Preferencia de tema**: preferencia local de interfaz, sin dato deportivo asociado.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: El archivo de referencia adjunto se conserva byte por byte en `referencias/hoy-escritorio-oscuro.png` y la comparación usa esa imagen, nunca una captura de la implementación como sustituto.
- **SC-002**: Se presentan capturas reales de Hoy a 1672 × 941 y 1920 × 1080 junto a la referencia y el propietario deja registrada su aprobación visual antes de que continúe el rediseño global.
- **SC-003**: Las diez secciones y todas las vistas secundarias inventariadas siguen disponibles y sus flujos principales funcionan con fixtures sintéticos sin errores inesperados de consola.
- **SC-004**: En las ocho resoluciones requeridas, ambos temas conservan contenido y controles legibles y no presentan scroll horizontal involuntario.
- **SC-005**: Claro y oscuro aplican la preferencia seleccionada en navegación y reapertura; sus gráficas, iconos, estados y foco mantienen contraste y significado coherentes.
- **SC-006**: Las pruebas offline abren el HTML React mediante `file://` sin backend, Internet ni peticiones externas, con fixtures sintéticos y sin tocar los paquetes ni los snapshots nativos.
- **SC-007**: No aparecen métricas, tendencias, recomendaciones, predicciones, datos históricos ni acciones que no procedan de FastAPI, del snapshot o de capacidades actuales.
- **SC-008**: Las verificaciones automatizadas de Playwright, regresión visual, Vitest, TypeScript strict, ESLint, Prettier, axe-core, API, offline, Python y CI aplicables quedan en OK o documentadas como pendientes con su motivo. La regeneración con PostgreSQL local y cualquier verificación que lea datos personales o escriba fuera de `frontend/` quedan pendientes por la excepción aprobada.
- **SC-009**: Se publica una comparación reproducible de rendimiento antes/después, usando el mismo harness, equipo, navegador, fixtures, viewport y condiciones; no se acepta una regresión medible respecto a `main` sin aprobación del propietario.
- **SC-010**: Las comprobaciones de accesibilidad automatizadas no reportan incumplimientos críticos y la revisión manual de teclado, foco, lector de pantalla, movimiento reducido y gráficas queda documentada.
- **SC-011**: La aplicación React conectada y el HTML offline se validan con fixtures sintéticos y sin peticiones externas. No se modifican ni regeneran los paquetes ni las fuentes de Cordova, Android o Connect IQ; sus verificaciones quedan explícitamente pendientes para respetar el alcance aprobado.
- **SC-012**: CI termina en verde, la arquitectura sigue teniendo un único frontend React, un backend FastAPI local y PostgreSQL local, y el propietario da su aprobación final antes del cierre.

## Supuestos

- El adjunto del usuario, confirmado en el mensaje del 2026-12-09, es la referencia visual original aprobada. Su tamaño es 1672 × 941 píxeles.
- El propietario ha limitado expresamente los cambios de producto a `frontend/`. Las excepciones aprobadas a los principios VI y VII permiten conservar los paquetes de Cordova/Android/Connect IQ sin regenerarlos y omitir el generador que lee PostgreSQL local; estas políticas están en la constitución 4.0.1 y en `.claude/rules/interfaz.md`.
- Los datos visibles en la referencia se consideran ejemplos visuales, como indica el propietario; los datos reales no se copiarán a fixtures, specs ni capturas versionadas.
- La spec 0093 está cerrada e integrada. Sus contratos y decisiones de arquitectura son el punto de partida; la regresión de rendimiento que aceptó el propietario es la línea base actual, no una autorización para empeorarla.
- La primera aprobación visual se limita a Hoy en escritorio oscuro. Tema claro, móvil y extensión a las demás pantallas requieren las aprobaciones indicadas.
- La lista de capacidades al comenzar el trabajo se contrastará con el frontend React y los inventarios aprobados de la spec 0093; no se inferirán funciones a partir de las capturas de referencia.
- La contribución al objetivo de media maratón es indirecta: mejora la lectura de la forma y el uso de la planificación vigente. No cambia entrenamiento ni objetivo deportivo.

## Datos sensibles *(obligatorio)*

- La imagen versionada contiene únicamente valores de ejemplo declarados por el propietario y no identifica a una persona. Los fixtures y capturas nuevas serán sintéticos y deterministas.
- No se leerán `.env`, `.garmin_tokens`, `data/`, snapshots generados ni la base local. No se incluirán datos reales de salud, peso, actividad, notas ni comidas en la spec, pruebas, capturas, logs o commits.
- FastAPI y PostgreSQL local mantienen sus límites, y ninguna prueba visual sincronizará ni escribirá en Garmin Connect.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Migrar Cordova a Capacitor | Excluido por la petición y la spec 0093 | baja | pendiente |
| P2 | Sustituir Android nativo o Connect IQ por otra tecnología | Excluido por la petición y la spec 0093 | baja | pendiente |
| P3 | Cambiar algoritmos, recomendaciones, predicciones o planes deportivos | Fuera del alcance de presentación | baja | pendiente |
| P4 | Ampliar la API o añadir métricas ausentes en el contrato actual | Requiere brecha demostrada y aprobación separada | media | pendiente |
| P6 | Revisión con lector de pantalla real (NVDA o Narrador) de las diez pestañas (T040) | La revisión técnica de teclado, foco, regiones, nombres, diálogo, gráficas, movimiento y táctil está en `evidencias/accesibilidad.md`; el lector real lo probó el propietario (tabla en ese fichero) | media | hecho (spec 0094, T040): Narrador y Chrome, cinco puntos «bien» según el propietario (2026-12-09), en `evidencias/accesibilidad.md` |
| P7 | Comparación de imágenes píxel a píxel contra una línea base (T039) | Hay 180 capturas y e2e, pero no diff automático | baja | pendiente |
| P8 | Rediseñar a medida cada pestaña distinta de Hoy y regenerar la carga más ligera (rendimiento +88 % aceptado) | Las demás pestañas toman el estilo común | baja | pendiente |
| P5 | Optimización integral del producto más allá de evitar regresiones del rediseño | Requiere objetivo y aprobación independientes | baja | pendiente |

## Registro de cambios de la spec

- 2026-12-09 — creada en estado `borrador` en `feature/0094-diseno-premium`, con la imagen adjunta confirmada por el propietario guardada como referencia canónica. Pendiente de aprobación del propietario.
- 2026-12-09 — aclaración: el propietario limita los cambios de producto al frontend y excluye Android, Connect IQ y los demás clientes nativos. Para respetar el principio VI, el borrador propone una excepción constitucional limitada a cambios puramente visuales del frontend; no se modifica la constitución hasta que se apruebe esta spec.
- 2026-12-09 — el propietario aprueba `spec.md`, incluida la excepción limitada al principio VI para mantener intactos Android, Connect IQ y los demás clientes nativos. Se autoriza preparar el plan; la implementación requiere aprobación independiente del plan.
- 2026-12-09 — el propietario aprueba el plan (`plan.md`); se autoriza generar tareas y realizar el análisis de coherencia. La implementación permanece a cargo de Claude Code después de completar esas fases y preparar el handoff.
- 2026-12-09 — el propietario aprueba la excepción limitada al principio VII para la spec 0094: no ejecutar el generador que lee PostgreSQL local o escribe fuera de `frontend/`; validar React y su salida offline con fixtures sintéticos y registrar como pendiente la generación omitida.
- 2026-12-09 — el propietario confirma que el límite incluye Cordova y todas las salidas empaquetadas: se valida únicamente el HTML offline producido por React; no se actualizan ni prueban paquetes nativos. La constitución queda en 4.0.1 para precisar este alcance.
- 2026-12-09 — Claude Code recibe el handoff (`comprobar.py transferencia` en OK) e inicia la implementación por T002; la spec pasa a `en curso`. Las aprobaciones de spec, plan y excepciones constan arriba.
- 2026-12-09 — el propietario dice «apruebo hoy» (antes de existir capturas, por lo que no cuenta como la aprobación de T015) y «sigue hasta el final, lo que quiero es implementar el diseño». Claude Code continúa con las tareas siguientes y presenta las capturas de Hoy junto a la referencia; los cambios que pida el propietario se aplican antes de dar T015 por aprobada.
- 2026-12-09 — el propietario aprueba Hoy (T015) tras ver las capturas de `capturas/` (1672×941, 1920×1080 y 390×844, claro y oscuro) junto a la referencia. Se sigue con el resto de pestañas.
- 2026-12-09 — el propietario acepta la regresión de rendimiento que queda tras optimizar (carga con datos pintados +88 %, filtrado +45 %, bytes +14 %; `evidencias/rendimiento.md`) para SC-009.
- 2026-12-09 — el propietario aprueba las versiones de Hoy en claro (1672×941 y 1920×1080) y en móvil (390×844, claro y oscuro) de `capturas/` como referencias de T036 y T037.
- 2026-12-09 — cerrada por Claude Code a petición del propietario («Ciérrala»): Hoy aprobado (claro, oscuro y móvil) y la regresión de rendimiento aceptada; 40+2 e2e, 106 pruebas, `build:offline` y comprobaciones en OK. T039 y T040 se cierran con lo ejecutado (capturas, e2e y axe) y sus límites pasan a P6 y P7; el resto de pestañas toma el estilo común (P8). Auditoría de Codex y «pásalo» pendientes.
- 2026-12-09 — auditoría de Codex (`audit.md`, commit 83baa3e): BLOQUEADA por A-01 (revisión manual de accesibilidad incompleta con T040 marcada `[X]`) y A-02 (handoff desactualizado). Claude Code reabre la spec (`en curso`), desmarca T040 y T046, ejecuta la revisión técnica con el navegador real (`evidencias/accesibilidad.md`; corrige encabezados, foco, diálogo y tamaño táctil en `frontend/`) y deja el handoff en `verificación`. El lector de pantalla real sigue sin ejecutarse (P6): lo cierra el propietario o el auditor. Ciclo de corrección 1.
- 2026-12-09 — el propietario confirma que ha hecho la prueba con lector de pantalla real (P6, T040), sin detallar el resultado de cada punto. Se marca T040; T046 y el cierre de la spec esperan a la reauditoría de Codex.
- 2026-12-09 — segunda auditoría de Codex (commit 350bb48): BLOQUEADA, una confirmación general no basta. Se devuelven T040 y P6 a pendiente hasta registrar el resultado de cada punto del lector de pantalla; se alinean `informe-final.md` y `handoff.md` (A-02 y A-03). Ciclo de corrección 2.
- 2026-12-09 — el propietario da el resultado de los cinco puntos de la prueba con lector real (Narrador y Chrome, todos «bien»). Se rellena la tabla de `evidencias/accesibilidad.md`, se marca T040 y se cierra P6. T046 y el cierre esperan a la reauditoría de Codex.
- 2026-12-09 — cerrada de nuevo por Claude Code tras la auditoría APROBADA de Codex (`audit.md`, commit auditado 2818914, 0 hallazgos) y por decisión del propietario: T040 con prueba de lector real (Narrador y Chrome, cinco puntos «bien»), P6 hecho y T046 marcada. Solo cambia documentación desde el commit auditado; Codex confirma ese cierre.
