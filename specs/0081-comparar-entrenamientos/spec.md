# Especificación: Comparar entrenamientos y evolución del rendimiento

**Carpeta**: `specs/0081-comparar-entrenamientos/`

**Creada**: 2026-12-06

**Estado**: cerrada

**Petición**: que el deportista compare dos entrenamientos de Garmin y sepa si mejora sin interpretar decenas de métricas: qué ha mejorado, qué ha empeorado y cómo ha evolucionado entre dos actividades. Botón «Comparar entrenamientos» en la lista de la pestaña Actividad, elegir dos actividades del mismo deporte, pantalla con las métricas principales y sus diferencias absolutas y porcentuales, una representación visual, un resumen generado por Claude en lenguaje sencillo y volver a la lista para comparar otras.

**Decisiones del usuario** (2026-12-06): resumen generado en local con reglas fijas, sin red, más un botón «Copiar para Claude» (opción C); la app nativa no se replica en este cambio.

**Usuario**: deportista aficionado con reloj Garmin, sin conocimientos avanzados de fisiología ni de datos.

**Qué aporta a la media**: ver la evolución entre sesiones parecidas (tiradas largas, rodajes y finales a ritmo de media de semanas distintas): si el mismo recorrido sale a mejor ritmo o con menos pulso. No cambia el plan ni los objetivos; es una herramienta de lectura.

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Comparar dos actividades del mismo deporte (Prioridad: P1)

En la pestaña **Actividad**, el usuario pulsa «Comparar entrenamientos», marca dos actividades del mismo deporte en la lista y ve una pantalla de comparación con, para cada métrica: el valor de la actividad más antigua (la **referencia**), el de la más reciente, la diferencia absoluta y la diferencia porcentual respecto a la referencia.

**Por qué esta prioridad**: es el núcleo de la petición; sin ella no hay nada más.

**Prueba independiente**: con dos carreras reales de Supabase, la comparación enseña los mismos valores que el detalle de cada actividad (que ya son los de Garmin) y las diferencias cuadran a mano.

**Escenarios de aceptación**:

1. **Dado** dos carreras de 5 km, la antigua a 6:00 min/km y la reciente a 5:30 min/km, **cuando** se comparan, **entonces** el ritmo se muestra como mejora de 30 s/km (−8,33 %).
2. **Dado** dos actividades elegidas en cualquier orden, **cuando** se comparan, **entonces** la referencia es siempre la más antigua y los porcentajes se calculan respecto a ella.
3. **Dado** una comparación abierta, **cuando** el usuario pulsa «Volver», **entonces** vuelve a la lista de actividades con los filtros que tenía y puede elegir otras dos, tantas veces como quiera.
4. **Dado** cualquier comparación, **cuando** termina, **entonces** ninguna actividad ha cambiado (ni en Supabase ni en Garmin Connect).

---

### Historia 2 - Saber de un vistazo qué ha mejorado y qué ha empeorado (Prioridad: P1)

Cada diferencia se ve con una barra o marca visual proporcional al cambio, y en **verde** (mejora) o **rojo** (empeora) solo cuando la interpretación es razonable; si no, en color **neutro**.

**Por qué esta prioridad**: es lo que evita al usuario interpretar las cifras.

**Prueba independiente**: casos de prueba con condiciones parecidas y con condiciones muy distintas; el color de cada métrica sigue la tabla de interpretación (supuestos).

**Escenarios de aceptación**:

1. **Dado** dos carreras de distancia y desnivel parecidos, **cuando** la reciente va más rápida, **entonces** el ritmo sale en verde.
2. **Dado** dos carreras con distancia o desnivel muy distintos, **cuando** se comparan, **entonces** se ve un aviso de cautela y el ritmo y la FC salen en neutro.
3. **Dado** cualquier comparación, **cuando** cambian distancia, tiempo, desnivel o calorías, **entonces** salen en neutro (más no es mejor ni peor por sí mismo).
4. **Dado** una FC media más baja con ritmo distinto o condiciones distintas, **cuando** se comparan, **entonces** sale en neutro: una FC más baja no se presenta como mejora sin condiciones parecidas.

---

### Historia 3 - Resumen en lenguaje sencillo (Prioridad: P2)

Debajo de las métricas, un resumen breve (3–5 frases) cuenta los cambios más relevantes en lenguaje llano, sin inventar métricas ni sacar conclusiones que los datos no respalden, y repite el aviso de cautela si lo hay.

**Por qué esta prioridad**: ayuda a quien no sabe leer las cifras, pero las métricas ya son útiles sin él.

**Prueba independiente**: para varias comparaciones, cada cifra del resumen está en la tabla de métricas y el texto no contiene diagnósticos médicos ni predicciones.

**Escenarios de aceptación**:

1. **Dado** una comparación, **cuando** se pide el resumen, **entonces** se ve que se está generando y después aparece el texto.
2. **Dado** un fallo al generar el resumen, **cuando** ocurre, **entonces** las métricas siguen visibles, se explica el fallo en una frase y hay un botón «Reintentar».
3. **Dado** un resumen, **cuando** se lee, **entonces** solo nombra métricas presentes en la comparación y no da consejos médicos.

Cómo se genera el resumen (decisión del usuario, opción C de «Datos sensibles»): en el propio dashboard, con reglas fijas y sin red, y con un botón «Copiar para Claude» que copia al portapapeles un texto con las métricas para que el usuario lo pegue él mismo en Claude si quiere. Nada se envía solo.

4. **Dado** una comparación, **cuando** se pulsa «Copiar para Claude», **entonces** el texto (solo deporte y métricas, sin nombre de la actividad, fecha exacta ni lugar) queda en el portapapeles y se confirma con un aviso; si el navegador no deja copiar, se enseña el texto para copiarlo a mano.

---

### Historia 4 - Encontrar las actividades entre muchas (Prioridad: P2)

En el modo de comparación, la lista se puede filtrar por **deporte** y por **fecha** (los periodos que ya tiene la pestaña y la búsqueda existente), y al marcar la primera actividad la lista se limita a su deporte.

**Prueba independiente**: con todo el histórico cargado, se llega a dos actividades de un deporte concreto de meses distintos en pocos toques, en escritorio y a 375 px.

**Escenarios de aceptación**:

1. **Dado** el modo de comparación, **cuando** se marca una carrera, **entonces** solo se pueden marcar otras carreras y se indica por qué.
2. **Dado** dos actividades marcadas, **cuando** se pulsa «Comparar», **entonces** se abre la comparación; con una sola, el botón está desactivado y dice cuántas faltan.

### Casos límite

- **Sin actividades** en Supabase o en el filtro: aviso claro («No hay actividades para comparar»).
- **Una sola actividad** de ese deporte: aviso de que hacen falta al menos dos del mismo deporte.
- **Deportes distintos** (por ejemplo, ciclismo frente a carrera), si llegan a elegirse: no se comparan y se avisa de que no son comparables.
- **Datos incompletos** (sin FC, sin desnivel, sin calorías): esa fila dice «Sin datos» y no tiene diferencia ni color.
- **Valores cero** en la referencia: la diferencia absoluta se ve y el porcentaje sale «—», sin errores ni `NaN`/`Infinity`.
- **Distancias o desniveles muy distintos**: aviso de cautela arriba y en el resumen.
- **Muchas actividades**: filtro por deporte y fecha (historia 4).
- **Resumen en curso**: indicador de que está trabajando; el resto de la pantalla se puede usar.
- **Error del resumen**: métricas visibles, mensaje y «Reintentar».
- **Móvil a 375 px y tema oscuro**: sin scroll horizontal y con las variables de color del tema.
- **Dashboard abierto como fichero o en la APK** (sin `notas_local.py`): la comparación funciona; el resumen, según la opción elegida.

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: La pestaña Actividad DEBE tener un botón «Comparar entrenamientos» visible junto a la lista.
- **FR-002**: El usuario DEBE poder marcar dos actividades de la lista y abrir su comparación; solo se comparan actividades del mismo deporte.
- **FR-003**: Si las dos actividades son de deportes distintos, el sistema DEBE avisar de que no son comparables y no enseñar diferencias.
- **FR-004**: La comparación DEBE enseñar, adaptadas al deporte: distancia, tiempo, ritmo medio (o velocidad media en ciclismo), FC media, FC máxima, desnivel positivo y calorías; las que no tengan sentido en el deporte (por ejemplo, distancia y ritmo en fuerza) no se enseñan.
- **FR-005**: Para cada métrica, el sistema DEBE enseñar la diferencia absoluta (en la unidad de la métrica) y la porcentual respecto a la actividad más antigua, con decimales con coma.
- **FR-006**: El ritmo DEBE compararse en segundos por km (o por 100 m en natación): 6:00 → 5:30 min/km es −30 s/km y −8,33 %, y se lee como mejora.
- **FR-007**: El sistema DEBE pintar cada diferencia con una representación visual proporcional y con color verde, rojo o neutro según la tabla de interpretación; ante la duda, neutro.
- **FR-008**: El sistema DEBE avisar de cautela cuando distancia o desnivel sean muy distintos (umbrales en supuestos).
- **FR-009**: Una métrica que falte en cualquiera de las dos actividades DEBE verse como «Sin datos», sin diferencia ni color.
- **FR-010**: Con la referencia a cero, el porcentaje DEBE verse «—» sin errores.
- **FR-011**: El sistema DEBE ofrecer un resumen en lenguaje sencillo de los cambios más relevantes, construido solo con las cifras de la comparación, sin métricas inventadas, sin diagnósticos médicos ni predicciones.
- **FR-012**: Mientras se genera el resumen DEBE verse que está trabajando; si falla, DEBE explicarse y poder reintentarse sin perder las métricas.
- **FR-013**: El usuario DEBE poder volver a la lista y hacer comparaciones ilimitadas.
- **FR-014**: Comparar NO DEBE escribir nada: ni en Supabase ni en Garmin Connect ni en ficheros.
- **FR-015**: En el modo de comparación, la lista DEBE poder filtrarse por deporte y fecha.
- **FR-016**: Los avisos de «sin actividades» y «una sola actividad del deporte» DEBEN ser claros y en español.
- **FR-017**: La comparación DEBE verse bien en escritorio y a 375 px, en tema claro y oscuro, sin recursos externos.
- **FR-018**: La comparación DEBE funcionar en la web y en la APK de Cordova (mismo HTML). En la app nativa no se replica en este cambio: se anota como «pendiente» en `android/paridad.json` (decisión del usuario; pendiente P4).
- **FR-019**: El usuario DEBE poder copiar al portapapeles un texto con las métricas de la comparación para pegarlo en Claude por su cuenta; nada se envía automáticamente a ningún servicio.

### Datos implicados

- **Actividad**: las actividades de Garmin ya guardadas en Supabase (esquema `garmin`) y que el dashboard ya recibe: tipo, fecha, distancia, duración, velocidad media, FC media y máxima, desnivel positivo y calorías. No se pide nada nuevo a Garmin ni se cambia la sincronización.
- **Comparación**: se calcula al vuelo en el navegador a partir de dos actividades; no se guarda.
- **Resumen**: texto generado a partir de la comparación; no se guarda.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: Con dos actividades de carrera, el usuario las elige y ve la comparación en la pestaña Actividad, en escritorio y a 375 px sin scroll horizontal.
- **SC-002**: 5 km a 6:00 min/km frente a 5 km a 5:30 min/km se muestra como mejora del ritmo de 30 s/km (−8,33 %) (prueba de la lógica).
- **SC-003**: Los valores de cada métrica coinciden con los del detalle de esa actividad en el dashboard (los de Garmin).
- **SC-004**: El resumen solo contiene cifras que están en la tabla de la comparación y se entiende sin saber de fisiología (revisión en 5 comparaciones reales).
- **SC-005**: Una actividad de ciclismo frente a una de carrera da el aviso de que no son comparables.
- **SC-006**: Se hacen al menos 10 comparaciones seguidas, volviendo a la lista, sin recargar y sin que cambie ninguna actividad.
- **SC-007**: Sin actividades, con una sola, con datos que faltan y con ceros, la pantalla da el aviso o «Sin datos»/«—» correspondiente, sin errores en la consola.
- **SC-008**: Con un fallo simulado del resumen, las métricas siguen visibles y «Reintentar» funciona.
- **SC-009**: `comprobar.py` (specs y android) y la generación (`build_dashboard.py`, sin sincronizar) terminan en OK.

## Supuestos

- **Mismo deporte** = mismo tipo de actividad de Garmin (Carrera con Carrera, Cinta con Cinta). Carrera y Cinta no se mezclan: el ritmo en cinta no es comparable con el de calle.
- **Métricas por deporte**: carrera, cinta y caminata, ritmo en min/km; ciclismo y spinning, velocidad en km/h; natación (si hay), ritmo por 100 m; fuerza, pilates, yoga y similares, solo tiempo, FC y calorías. Otros tipos: tiempo, distancia si la hay, FC, desnivel y calorías.
- **Tabla de interpretación** (color):
  - Ritmo o velocidad: verde si mejora y rojo si empeora **solo** si las condiciones son parecidas (distancia dentro de ±20 % y desnivel con menos de 50 m de diferencia o dentro de ±30 %); si no, neutro. Cambios de menos del 1 % se consideran iguales (neutro).
  - FC media: verde si baja y rojo si sube **solo** con condiciones parecidas **y** ritmo igual o mejor (dentro de ±3 %); si no, neutro.
  - FC máxima, distancia, tiempo, desnivel y calorías: siempre neutro.
- **Aviso de cautela**: distancia fuera de ±20 % o desnivel con más de 50 m y más de un 30 % de diferencia.
- Las cifras de cada actividad son las que el dashboard ya enseña en su detalle, que vienen de Garmin; no se recalculan desde los puntos GPS.
- La comparación no se guarda ni se comparte: al recargar, se vuelve a la lista.
- El resumen se pide al abrir la comparación (o con un botón, según la opción de privacidad elegida) y nunca bloquea las métricas.

## Datos sensibles *(obligatorio)*

- Toca datos de salud y entrenamiento (FC, ritmos, calorías) que **ya** están en el dashboard; las métricas se calculan en el navegador y no salen del ordenador.
- **El resumen es la decisión de privacidad de esta spec.** La constitución (principio II, no negociable) dice que NUNCA van datos de salud a servicios externos. Opciones:

| Opción | Cómo se genera el resumen | Qué sale del ordenador | Implicaciones |
|---|---|---|---|
| **A** (recomendada) | Local, con reglas fijas a partir de las diferencias (frases plantilla en español). | Nada. | Cumple la constitución sin tocarla; funciona también en fichero y APK; no inventa por construcción. No lo escribe un modelo: es menos natural y no es literalmente «de Claude». El indicador de trabajo y el reintento casi no hacen falta. |
| **B** | `notas_local.py` llama a la API de Claude con una clave `ANTHROPIC_API_KEY` guardada solo en `.env` (nunca en el HTML ni en git). Se envían solo las métricas de la comparación (deporte, valores y diferencias), sin nombre, fecha, lugar, GPS ni identificadores; nada se registra. | Las métricas de las dos actividades (incluida la FC) a Anthropic. | Exige **cambiar el principio II** (versión mayor de la constitución) y la regla `privacidad.md` para permitir esta excepción concreta. Solo funciona con el programa local abierto y con internet; tiene coste por uso; hay que validar que el texto no invente cifras. |
| **C** | A + un botón «Copiar para Claude» que copia al portapapeles un texto con las métricas y unas instrucciones, para que el usuario lo pegue él mismo en Claude si quiere. | Nada automáticamente; solo lo que el usuario decida pegar. | Cumple la constitución; la decisión de enviar es del usuario en cada caso. |

- Ninguna opción guarda la comparación ni el resumen, ni los pone en registros, commits o specs.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Comparar más de dos actividades o una actividad con la media de un periodo | Petición (evolución del rendimiento) | baja | pendiente |
| P2 | Comparar parciales (km a km) de dos actividades del mismo recorrido | Spec 0081 | media | pendiente |
| P4 | Comparación en la app nativa (Kotlin) | Decisión del usuario en la spec 0081 | media | pendiente |
| P3 | Planes automáticos, predicción de marcas, comparación con otros deportistas, modificar Garmin, diagnósticos médicos, comparaciones programadas y exportar a PDF | Petición (fuera de alcance) | — | descartado (fuera de alcance por petición) |

## Registro de cambios de la spec

- 2026-12-06 — creada.
- 2026-12-06 — aclaraciones del usuario: resumen local con reglas fijas + «Copiar para Claude» (opción C, sin cambiar la constitución); la app nativa queda pendiente en `android/paridad.json`.
- 2026-12-06 — aprobada por el usuario.
- 2026-12-06 — plan aprobado; implementada y verificada (comprobar.py comparar con 42 casos, generación sin sincronizar y navegador en escritorio y a 375 px).
- 2026-12-06 — cerrada. Pendientes P1, P2 y P4 siguen abiertos; P3, descartado por la petición.
