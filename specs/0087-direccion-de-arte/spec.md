# Especificación: Dirección de arte del dashboard

**Carpeta**: `specs/0087-direccion-de-arte/`

**Creada**: 2026-12-07

**Estado**: cerrada

**Petición**: lo que pidió el usuario: "Actúa como un director de arte exigente y haz un análisis exhaustivo del diseño del dashboard para mejorarlo, y prepara una spec con las mejoras propuestas. No implementes nada: solo el análisis y la spec, para que el usuario la apruebe."

## Aportación a la media maratón

No cambia ritmos, umbral, tiradas ni volumen. Aporta de forma indirecta: el dashboard es la herramienta diaria para decidir la sesión y leer la recuperación, y hoy esas decisiones se leen peor de lo que deberían (contraste, jerarquía, gráficos que exageran o confunden, navegación móvil de dos toques). Con la mejora, la sesión del día, el estado de recuperación y la tendencia hacia la media se entienden de un vistazo, en el ordenador y en el móvil.

## Cómo se hizo la revisión

- Dashboard generado hoy (sin sincronizar Garmin), servido en local y revisado en el navegador **en escritorio (1366 px)** y **a 375 px**, en **tema claro y oscuro**, pestaña por pestaña y leyendo los textos.
- Mediciones automáticas en la página (no se guardan): contraste WCAG de cada texto visible frente a su fondo real, tamaños y pesos de letra, objetivos táctiles a 375 px, elementos fijos, tablas que desbordan y scroll interior.
- Lectura del código de la interfaz: estilos generados por `build_dashboard.py`, `ui/mobile.css` y los `ui/*.js` que pintan tarjetas y gráficos.
- Notas y Nutrición se vieron sin el programa local (`notas_local.py`), es decir, en su **estado de error**; el estado con datos de esas dos pestañas queda por revisar en la implementación.
- Los hallazgos se describen por su lógica y su aspecto, **sin valores de salud ni de peso** (regla `privacidad.md`).

## Hallazgos de la revisión

Cada hallazgo: pestaña, qué se ve, por qué es un problema y la mejora propuesta. Los identificadores `H-Cn` (crítico), `H-In` (importante) y `H-Mn` (menor) los citan los requisitos.

### Críticos

| ID | Pestaña | Qué se ve | Por qué es un problema | Mejora propuesta |
|---|---|---|---|---|
| H-C1 | Peso | «Evolución del peso» dibuja dos series («cada línea con su escala») con **un solo eje etiquetado**; una de las dos líneas apenas se distingue. «Grasa y agua» hace lo mismo: el eje repite la misma etiqueta en varias marcas por redondeo y las líneas **se cruzan** aunque no estén en la misma escala. | Un gráfico de doble escala sin segundo eje es engañoso: el cruce y las pendientes no significan nada y el lector no sabe a qué serie corresponde cada marca. Es la pestaña donde más importa no exagerar cambios pequeños. | Una serie por gráfico (pequeños múltiplos alineados en fecha) o, si se comparan, un índice normalizado con su eje rotulado. Nunca dos escalas sobre un eje. Marcas del eje sin repetidos y con la precisión que piden los datos. |
| H-C2 | Forma | «Ritmo en carrera» enseña en el eje vertical **etiquetas imposibles** (un ritmo negativo y otro de decenas de minutos por km): un valor atípico fija la escala y aplasta el resto en una franja. El eje horizontal va **por carrera** pero se rotula con fechas: la marca central no es la fecha central (a 375 px se lee «31 dic · 18 dic · 5 dic»). «FC media en carrera» y «Eficiencia» comparten el problema del eje. | Un eje que miente invalida el gráfico: ni la tendencia ni las fechas se pueden leer. Es la tarjeta que debería decir si el ritmo mejora de cara a la media. | Dominio del eje acotado a valores plausibles (atípicos marcados aparte, no escalando el gráfico); eje temporal real o, si se mantiene por carrera, rotularlo como «carreras» con la fecha solo en las marcas que le corresponden. Media móvil visible como línea principal y los puntos crudos atenuados. |
| H-C3 | Todas | **Contraste por debajo de WCAG AA**. Oscuro: los botones principales («Ver sesión», «Reintentar», segmentos activos) tienen texto blanco sobre azul claro, **2,6:1**. Claro: las etiquetas de fila en amarillo («Desayuno»…) **1,9:1** y en turquesa («Sesión»…) **2,5:1** en Hoy y Nutrición; los chips de estado de Agenda («Cumplido» 2,9:1, «Pendiente» 2,3:1, «Extra…»/«Más largo» 2,8:1); el verde de mejora (3,3:1) en Forma, Peso, Plan y Hoy. Además los textos de los gráficos están a 11 px. | Texto ilegible a pleno sol en el móvil, en la pista o con la vista cansada; incumple el estándar de accesibilidad que el proyecto ya da por cumplido. | Paleta semántica con variantes de texto que pasen 4,5:1 (3:1 en texto grande) en los dos temas; botón principal oscuro con texto oscuro o azul más profundo; chips con texto oscuro sobre fondo tintado. |
| H-C4 | Navegación (375 px) | Las 10 pestañas están detrás de una **hamburguesa**; la cabecera dice siempre «Mis entrenamientos» y **no qué pestaña está abierta**; cambiar de pestaña cuesta dos toques. En Actividad la cabecera fija con filtros ocupa **188 px de 812 (23 % de la pantalla)** y es translúcida: el contenido se ve por detrás. | La app se usa sobre todo en el móvil y a diario (Hoy, Agenda, Plan). Perder la orientación y un cuarto de la pantalla castiga justo el uso principal. | Barra inferior con las 4–5 pestañas más usadas y «Más» para el resto; la cabecera enseña el nombre de la pestaña activa. Filtros de Actividad no fijos en móvil (o plegados en un botón «Filtros») y cabecera fija opaca de altura contenida. |

### Importantes

| ID | Pestaña | Qué se ve | Por qué es un problema | Mejora propuesta |
|---|---|---|---|---|
| H-I1 | Todas | **Sin escala tipográfica**: 21 tamaños distintos en los estilos (de 9 a 30 px, con medios píxeles como 10,5 / 11,5 / 13,5); hasta 14 tamaños en la pestaña Plan; muchos textos secundarios a 11–11,5 px; títulos de sección a 11,5 px en mayúsculas espaciadas. | La jerarquía se vuelve ruido: todo parece igual de importante o igual de pequeño. Textos por debajo de 12 px fatigan en el móvil. | Escala cerrada de 6 pasos (por ejemplo 12 · 14 · 16 · 20 · 24 · 32) con interlineado por paso, 3 pesos (400 · 600 · 700) y ningún texto por debajo de 12 px, también en ejes y leyendas. |
| H-I2 | Todas (código) | **Tokens duplicados y valores sueltos**: dos bloques `:root` con valores distintos para el fondo, el texto, el texto secundario y la sombra; el tema oscuro se define tres veces con fondos diferentes; 38 colores hexadecimales sueltos en los estilos, 27 más en `ui/*.js` y 13 en `build_dashboard.py`; 18 radios de borde distintos; 193 atributos `style=` en línea. | Cada pantalla se ve un poco distinta, el modo oscuro no es fiable y cualquier ajuste hay que hacerlo en decenas de sitios. | Un único juego de tokens (color semántico, espaciado en escala de 4, 3 radios, 2 sombras, tipografía) definido una vez para claro y oscuro, y usado por estilos, gráficos y tarjetas. |
| H-I3 | Todas | La fuente declarada es **Inter**, pero no va incluida en el HTML: en Windows se ve Segoe UI, en Android Roboto, en iOS SF. | La misma pantalla cambia de ancho y de carácter según el dispositivo; los números no se alinean igual en las tarjetas de métricas. | Declarar con honestidad una pila de sistema bien elegida (decisión por defecto) o incluir la fuente embebida en el propio HTML, respetando «sin recursos externos». Cifras tabulares en métricas y tablas. |
| H-I4 | Hoy, Resumen, Agenda, Forma, Actividad, Plan, Nutrición | **Color sin significado estable**: el mismo naranja es «aviso» en Recuperación, «más largo», «extra» y «cambiado» en Agenda, el tipo «Carrera» en Actividad, el día «Duro» en Nutrición y el gráfico de ritmo en Forma. Las tarjetas llevan bordes de color (turquesa, naranja, amarillo, rojo, morado, azul) que no codifican nada. Rojo/verde como única diferencia en sueño, cumplimiento y deltas. Varios tipos de actividad comparten tono (Carrera y Cinta; Ciclismo y Spinning). | El color deja de comunicar y lo que importa (un aviso) no destaca. Rojo/verde no lo distingue una parte de la población. | Tres familias de color con reglas: **estado** (bien · aviso · mal · neutro), **tipo de actividad** (una paleta fija, la misma en Actividad, Agenda, Plan y Nutrición) y **acento** (acción). Bordes de tarjeta solo para estado. Todo estado lleva también icono o texto, no solo color. |
| H-I5 | Todas | **Iconos con emojis** (corredor, pesas, pulmones, corazón, bandera, medallas, luna…) mezclados con signos de texto (✓, ❗, ◐, ☀) y con iconos SVG (menú, sincronizar). La leyenda del calendario del Plan es una línea de emojis. | Cada sistema dibuja los emojis distinto, a todo color y con pesos visuales dispares; restan seriedad y no siguen el tema oscuro. | Un único juego de iconos SVG de trazo, monocromo, que hereda el color del texto, con nombre accesible. Emojis fuera de la interfaz (pueden quedar en textos del usuario, como las Notas). |
| H-I6 | Hoy, Resumen, Agenda | **Repeticiones**: en Hoy el título de la sesión aparece tres veces (tarjeta principal, línea «Hoy · …» de «Qué hacer» y fila «Sesión»). En Resumen la misma alerta de intensidad está en «Prioridades» y en «A vigilar». En Agenda cada día repite en un párrafo los números de la línea de métricas de encima (sueño, VFC, Body Battery…). | Más texto que leer para la misma información; el ojo no sabe dónde está el dato bueno. | Cada dato en un solo sitio por vista: la tarjeta principal manda; «Qué hacer» solo añade indicaciones, ritmo y duración; el párrafo de Agenda solo dice lo que las métricas no dicen (la valoración). |
| H-I7 | Plan, Resumen | Plan abre con un párrafo largo y **10 cajas de bloque iguales**, sin destacar el bloque actual; a 375 px son varias pantallas antes de llegar a algo útil. En Resumen las 6 métricas clave pesan lo mismo y la primera es la más débil al empezar la semana. | La jerarquía no responde a «¿dónde estoy y qué viene?». | Línea temporal compacta de bloques con el actual resaltado y los demás plegados; el párrafo de objetivos resumido en 2–3 líneas con «ver más». En Resumen, una métrica protagonista y las demás secundarias. |
| H-I8 | Forma, Peso, Plan, Nutrición | **Tablas difíciles**: «Mejores marcas» y «Pasos y calorías» con scroll vertical **dentro** de la tarjeta; «Historial de la báscula» desborda **incluso en escritorio** y corta la última cabecera; a 375 px las tablas de Plan, Nutrición y Peso se desplazan en horizontal (hasta tres veces el ancho de la pantalla). La columna «Objetivo» de pasos repite el mismo valor en todas las filas. | El scroll anidado atrapa el dedo en el móvil; lo que queda fuera no se ve. | Sin scroll interior vertical: listas con «ver más». A 375 px, tablas convertidas en filas-tarjeta con las 2–3 columnas prioritarias y el resto al desplegar. Columnas constantes, fuera (se dicen una vez en el título). |
| H-I9 | Nutrición, Forma, Plan (375 px) | Longitud: Nutrición ronda **7,4 pantallas**, Forma unas 7 y Plan unas 6. | Lo del día queda enterrado; el usuario hace scroll en lugar de leer. | Orden por uso (lo de hoy arriba), secciones de consulta plegables (ejemplos de menú, reglas, claves del plan) y un objetivo de longitud por pestaña. |
| H-I10 | Forma, Actividad, Nutrición, Resumen | **Gráficos poco honestos o difíciles de leer**: «Volumen semanal» de Actividad con una semana atípica que fija la escala; el gráfico de peso de Nutrición con el eje muy recortado, que convierte cambios pequeños en pendientes fuertes; FC diaria en dientes de sierra; colores de serie elegidos por gráfico; leyendas de 11 px separadas del dato; la barra «semana en curso (plan)» casi invisible. | Un gráfico debe dejar ver la tendencia sin exagerarla; aquí a veces la oculta y a veces la inventa. | Reglas comunes de gráficos: eje desde cero en barras; eje recortado solo en líneas y con la escala visible; atípicos recortados y señalados; color de serie por significado; leyenda directa al final de la línea; texto mínimo 12 px; descripción accesible del gráfico. |
| H-I11 | Notas, Nutrición, Hoy, Resumen | **Estados vacíos y de error sin diseñar**: sin el programa local, Notas es una tarjeta casi vacía y Nutrición abre con un aviso con borde azul (aspecto de información) y un botón principal «Reintentar» que no lo arregla; al empezar la semana Hoy y Resumen enseñan «0,0 km» con la barra vacía, que se lee como un fallo. | El primer contacto con la pestaña parece roto; un botón que no resuelve nada frustra. | Componente común de estado (vacío · sin conexión · error) con icono, explicación breve, qué hacer y la acción que sí sirve (o ninguna). Inicio de semana en tono neutro («la semana empieza hoy: X km previstos»). |
| H-I12 | Actividad, Forma | **Textos sin traducir o desiguales**: tipos «indoor cardio» y «hiit» en inglés y minúscula; «Ciclismo en sala» junto a «Spinning» y «Cinta». | Incumple «todo en español» y rompe la consistencia del filtro. | Diccionario único de nombres de tipo, en español y con mayúscula inicial, aplicado en filtros, listas, gráficos y calendario. |

### Menores

| ID | Pestaña | Qué se ve | Por qué es un problema | Mejora propuesta |
|---|---|---|---|---|
| H-M1 | Todas (escritorio) | Al pasar de una pestaña larga a una corta (Artículos, Notas) desaparece la barra de desplazamiento y **toda la cabecera salta** unos 30 px. | Sensación de inestabilidad al navegar. | Reservar el hueco de la barra de desplazamiento siempre. |
| H-M2 | Plan, Nutrición, Peso, Resumen, Forma | **Rejillas con huecos**: «Claves del plan» en 4 + 2; ejemplos de menú en 2 + 1; «Edad corporal» sola en una tarjeta alta junto a un gráfico; en Resumen «A vigilar» medio vacía junto a «Lo que va bien»; «Zapatillas» con mucho blanco. | Composición descuidada; el blanco no agrupa nada. | Rejilla de 12 columnas con anchos por tipo de tarjeta y reglas para el último elemento (ocupa la fila o se agrupa). |
| H-M3 | Todas (375 px) | El botón flotante de sincronizar **tapa el final de las líneas** de texto y no hay margen inferior que lo compense. | Se pierde texto y se toca sin querer. | Margen inferior igual a la altura del botón; con barra inferior (H-C4), el botón pasa a la cabecera o a la barra. |
| H-M4 | Nutrición, Actividad, Plan, pie (375 px) | **Objetivos táctiles pequeños**: hasta 36 por debajo de 44 px en Nutrición (días del calendario de comidas), 23 en Actividad (chips de tipo), flechas del calendario del Plan de 32 px y enlace «Volver a leer» de 16 px de alto. | Toques fallidos en el móvil. | Mínimo 44 × 44 px de zona táctil (aunque el dibujo sea menor). |
| H-M5 | Plan | Calendario: títulos de sesión cortados con puntos suspensivos; el bloque del club en morado saturado domina todo el mes; la leyenda dice «en lila» y el color es violeta intenso; a 375 px siete días más la columna de semana se aprietan. | Lo más llamativo no es lo más importante y el texto no se lee. | Días con el tipo (icono + color de tipo) y kilómetros; el título al tocar el día; el club como un tipo más; la columna de semana bajo la fila en móvil; leyenda con los mismos iconos. |
| H-M6 | Plan | «Ritmos de referencia»: frases largas en titular grande y negrita (3–5 líneas a 375 px) y una nota de pie diminuta apretada junto al título. | El titular deja de ser un titular. | El ritmo como dato (grande) y la explicación como texto secundario; la nota bajo la tarjeta, a tamaño legible. |
| H-M7 | Hoy, Nutrición (375 px) | Tablas etiqueta/valor a dos columnas: la etiqueta ocupa el 40 % del ancho y el valor se parte en muchas líneas. | Párrafos estrechos y largos. | A 375 px, etiqueta encima del valor. |
| H-M8 | Todas | Pie con texto de 11 px y descargo de responsabilidad suelto fuera de tarjeta; cabeceras de sección todas en mayúsculas espaciadas; pesos 800 solo en Plan. | Detalles que restan acabado. | Pie y descargos con el estilo de texto secundario de la escala; mayúsculas solo para una categoría de etiqueta; sin pesos fuera de la escala. |
| H-M9 | Cabecera | El botón de tema cambia entre tres estados (automático, claro, oscuro) con un símbolo distinto en cada uno y sin texto visible. | No se sabe qué hará el siguiente toque ni en qué modo se está. | Selector de tres opciones con nombre (o menú) y el estado actual anunciado. |

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Leer sin esfuerzo, en claro y en oscuro (Prioridad: P1)

El usuario abre cualquier pestaña, en el ordenador o en el móvil y con cualquier tema, y todos los textos, botones, chips y gráficos se leen con contraste suficiente y un tamaño mínimo cómodo.

**Por qué esta prioridad**: es el fallo más extendido (H-C3, H-I1) y afecta a todas las pestañas; sin legibilidad, lo demás no sirve.

**Prueba independiente**: medición automática de contraste y tamaños en las 10 pestañas, en claro y en oscuro, en escritorio y a 375 px.

**Escenarios de aceptación**:

1. **Dado** el tema oscuro, **cuando** se abre Hoy, **entonces** el botón «Ver sesión» tiene contraste de al menos 4,5:1.
2. **Dado** el tema claro, **cuando** se abren Hoy y Nutrición, **entonces** las etiquetas de comida y de sesión tienen contraste de al menos 4,5:1.
3. **Dado** cualquier pestaña, **cuando** se mide, **entonces** ningún texto (incluidos ejes y leyendas) baja de 12 px.

---

### Historia 2 - Gráficos que dicen la verdad (Prioridad: P1)

El usuario mira la evolución del peso, la composición corporal y su ritmo en carrera y puede leer la tendencia sin que una escala doble, un valor atípico o un eje mal rotulado la invente o la oculte.

**Por qué esta prioridad**: H-C1 y H-C2 llevan a conclusiones falsas sobre el progreso hacia la media y el peso objetivo.

**Prueba independiente**: pestañas Peso y Forma: cada gráfico tiene un eje por escala, etiquetas de eje dentro del rango de los datos y fechas coherentes con su posición.

**Escenarios de aceptación**:

1. **Dado** el gráfico de evolución del peso, **cuando** se abre Peso, **entonces** cada magnitud tiene su propio gráfico o su propio eje rotulado, y no hay dos escalas sobre un solo eje.
2. **Dado** una carrera con un valor atípico, **cuando** se abre Forma, **entonces** el eje de ritmo solo enseña ritmos plausibles y el atípico aparece señalado aparte.
3. **Dado** un gráfico por carrera, **cuando** se leen sus marcas, **entonces** cada fecha rotulada corresponde a la carrera que está en esa posición.

---

### Historia 3 - Moverse por el móvil con un toque (Prioridad: P1)

En el móvil, el usuario ve en todo momento en qué pestaña está y pasa a Hoy, Agenda o Plan con un solo toque; ninguna barra fija le roba más de una franja estrecha de pantalla.

**Por qué esta prioridad**: H-C4; el uso diario es en el móvil.

**Prueba independiente**: a 375 px, cambiar entre las pestañas principales y medir los toques y la altura de lo fijo.

**Escenarios de aceptación**:

1. **Dado** el móvil, **cuando** se abre cualquier pestaña, **entonces** su nombre se ve en pantalla sin abrir ningún menú.
2. **Dado** el móvil, **cuando** el usuario quiere ir a una de las pestañas principales, **entonces** lo hace con un toque.
3. **Dado** Actividad a 375 px, **cuando** se desplaza la lista, **entonces** lo fijo en pantalla no supera el 15 % de la altura.

---

### Historia 4 - Un lenguaje visual único (Prioridad: P2)

Todas las pestañas comparten la misma escala tipográfica, los mismos colores con significado, el mismo juego de iconos y los mismos componentes (tarjeta, métrica, chip, botón, tabla, gráfico, estado vacío).

**Por qué esta prioridad**: H-I2, H-I3, H-I4, H-I5; es la base que mantiene la mejora en el tiempo, pero las historias P1 se pueden entregar antes.

**Prueba independiente**: recuento en los estilos y en la página de tamaños, colores sueltos, radios e iconos emoji.

**Escenarios de aceptación**:

1. **Dado** el código de la interfaz, **cuando** se revisa, **entonces** los colores, tamaños, espacios y radios salen de un único juego de tokens para los dos temas.
2. **Dado** cualquier pestaña, **cuando** aparece un estado (cumplido, aviso, mal, pendiente), **entonces** usa el mismo color, el mismo icono y el mismo texto que en las demás.
3. **Dado** un tipo de actividad, **cuando** aparece en Actividad, Agenda, Plan o Nutrición, **entonces** lleva el mismo nombre en español, el mismo icono y el mismo color.

---

### Historia 5 - Menos texto, mejor ordenado (Prioridad: P2)

El usuario encuentra cada dato una sola vez por vista, lo de hoy arriba y lo de consulta plegado; las tablas no esconden columnas ni atrapan el dedo.

**Por qué esta prioridad**: H-I6 a H-I9 y H-I11; mejora el uso diario pero depende de los componentes de la historia 4.

**Prueba independiente**: lectura de Hoy, Resumen y Agenda buscando repeticiones; longitud de Nutrición, Forma y Plan a 375 px; tablas sin scroll horizontal ni interior.

**Escenarios de aceptación**:

1. **Dado** Hoy, **cuando** se lee, **entonces** el título de la sesión aparece una sola vez.
2. **Dado** Nutrición a 375 px, **cuando** se mide, **entonces** su longitud baja al menos un 30 % frente a la medida de esta revisión.
3. **Dado** Notas sin el programa local, **cuando** se abre, **entonces** se ve un estado de error diseñado que explica cómo abrir el dashboard y no ofrece una acción que no resuelve nada.

---

### Historia 6 - Acabado (Prioridad: P3)

Los detalles menores (H-M1 a H-M9) quedan resueltos: la cabecera no salta, las rejillas no dejan huecos, el botón de sincronizar no tapa texto, los objetivos táctiles miden 44 px y el selector de tema dice lo que hace.

**Por qué esta prioridad**: pulido; no bloquea el uso.

**Prueba independiente**: revisión visual por pestaña y medición de objetivos táctiles a 375 px.

**Escenarios de aceptación**:

1. **Dado** el escritorio, **cuando** se pasa de Forma a Artículos, **entonces** la cabecera no se mueve.
2. **Dado** el móvil, **cuando** se mide cualquier control, **entonces** su zona táctil es de al menos 44 × 44 px.

### Casos límite

- **Sin datos de Garmin o Supabase sin conexión**: cada pestaña enseña el estado vacío o de error común (H-I11), no tarjetas vacías ni ceros que parezcan fallos.
- **Inicio de semana (lunes sin actividad)**: los kilómetros hechos se enseñan en tono neutro, no como incumplimiento.
- **Series con un solo punto o dos**: los gráficos de Peso no dibujan pendientes engañosas; con pocos puntos, se enseñan como valores con su diferencia.
- **Valores atípicos** (un reloj que registra un ritmo imposible, una semana con muchos km): el eje no se deforma y el atípico se señala.
- **Tema automático**: si el sistema está en oscuro y el usuario no ha elegido, se aplica el mismo juego de tokens oscuro que con la elección manual (hoy hay tres definiciones distintas).
- **Textos largos** (nombres de sesión, actividades con nombre largo): se parten en líneas sin cortar información clave; el truncado solo se usa con el texto completo accesible al tocar.
- **APK de Cordova**: es el mismo HTML, así que recibe la mejora sin cambios propios; la app nativa queda fuera (ver Supuestos y pendientes).

## Requisitos *(obligatorio)*

### Requisitos funcionales

**Legibilidad y contraste (H-C3, H-I1, H-I3)**

- **FR-001**: Todo texto visible del dashboard DEBE tener un contraste de al menos 4,5:1 frente a su fondo real (3:1 si es texto grande), en tema claro y oscuro, incluidos botones, chips, etiquetas de color y textos de gráficos.
- **FR-002**: El dashboard DEBE usar una escala tipográfica cerrada de 6 tamaños como máximo, con 3 pesos como máximo, y ningún texto (ni ejes ni leyendas) por debajo de 12 px.
- **FR-003**: La tipografía DEBE ser la misma declarada y vista en todos los dispositivos (pila de sistema declarada con honestidad o fuente embebida en el HTML), y las cifras de métricas y tablas DEBEN ser tabulares.

**Gráficos (H-C1, H-C2, H-I10)**

- **FR-004**: Ningún gráfico DEBE representar dos magnitudes de escala distinta sobre un único eje; cada escala tiene su gráfico o su eje rotulado.
- **FR-005**: Los ejes DEBEN rotular solo valores dentro del rango plausible de los datos, sin etiquetas repetidas; los valores atípicos DEBEN recortarse y señalarse en lugar de fijar la escala.
- **FR-006**: Un eje horizontal rotulado con fechas DEBE ser proporcional al tiempo; si el gráfico va por sesión, DEBE rotularse como tal y cada fecha DEBE corresponder a su posición.
- **FR-007**: Los gráficos de barras DEBEN empezar en cero; los de líneas con eje recortado DEBEN enseñar la escala; cada serie DEBE tener color por significado, leyenda junto al dato y una descripción accesible.

**Navegación (H-C4, H-M9)**

- **FR-008**: A 375 px, la pestaña activa DEBE verse siempre en pantalla y las pestañas principales DEBEN estar a un toque (barra inferior con «Más» para el resto); en escritorio se mantiene la barra superior.
- **FR-009**: Los elementos fijos en pantalla NO DEBEN superar el 15 % de la altura a 375 px y DEBEN ser opacos.
- **FR-010**: El selector de tema DEBE enseñar sus tres opciones (automático, claro, oscuro) con nombre y anunciar la activa.

**Sistema visual (H-I2, H-I4, H-I5, H-I12)**

- **FR-011**: Colores, tamaños, espacios (escala de 4 px), radios (3 como máximo) y sombras (2 como máximo) DEBEN salir de un único juego de tokens, definido una vez para claro y otra para oscuro, usado también por los gráficos y los `ui/*.js`.
- **FR-012**: El color DEBE seguir tres familias con significado fijo: estado (bien, aviso, mal, neutro), tipo de actividad (una paleta única) y acento (acción); ningún estado DEBE comunicarse solo con color.
- **FR-013**: Los iconos de la interfaz DEBEN venir de un único juego SVG monocromo que hereda el color del texto; la interfaz NO DEBE usar emojis como iconos.
- **FR-014**: Los nombres de tipo de actividad DEBEN salir de un único diccionario en español, con mayúscula inicial, igual en filtros, listas, gráficos y calendarios.

**Contenido, componentes y estados (H-I6 a H-I9, H-I11)**

- **FR-015**: Cada dato DEBE aparecer una sola vez por vista en Hoy, Resumen y Agenda (sesión del día, alertas, métricas del día).
- **FR-016**: Las pestañas DEBEN ordenar primero lo del día y plegar las secciones de consulta (ejemplos de menú, reglas, claves del plan, bloques no actuales).
- **FR-017**: Ninguna tarjeta DEBE tener scroll vertical interior, y a 375 px ninguna tabla DEBE obligar a desplazarse en horizontal: se reduce a sus columnas prioritarias con el detalle al desplegar.
- **FR-018**: Los estados vacío, sin conexión y error DEBEN usar un componente común con explicación y, solo si existe, la acción que lo resuelve; el inicio de semana DEBE enseñarse en tono neutro.
- **FR-019**: El bloque actual del plan DEBE destacarse sobre los demás y la pestaña Resumen DEBE tener una métrica protagonista.

**Acabado (H-M1 a H-M8)**

- **FR-020**: Cambiar de pestaña NO DEBE desplazar la cabecera; las rejillas NO DEBEN dejar huecos sueltos; el botón de sincronizar NO DEBE tapar contenido; toda zona táctil a 375 px DEBE medir al menos 44 × 44 px.
- **FR-021**: Las mejoras NO DEBEN cambiar ningún dato, cálculo, texto del plan ni la coherencia entre pestañas (regla `coherencia.md`), y el HTML DEBE seguir sin recursos externos.

### Datos implicados

- **Ningún dato nuevo.** Cambia cómo se enseñan los datos que ya llegan al dashboard (`datos_dashboard.py`, `coach.py`, plan de Supabase). Los nombres de tipo de actividad (FR-014) son textos de interfaz, no datos del usuario.

## Criterios de éxito *(obligatorio)*

### Resultados medibles

- **SC-001**: Una comprobación automática en el navegador recorre las 10 pestañas en claro y en oscuro, en escritorio y a 375 px, y encuentra **0 textos** por debajo de AA (hoy: fallos en 8 de 10 pestañas entre los dos temas).
- **SC-002**: Los estilos usan **6 tamaños de letra o menos** (hoy 21) y la página no tiene ningún texto por debajo de 12 px (hoy, todos los textos de gráficos están a 11 px).
- **SC-003**: Hay **un único** juego de tokens por tema (hoy dos bloques de tokens claros y tres definiciones del oscuro), **0 colores** hexadecimales fuera de él en estilos, `ui/*.js` y `build_dashboard.py` (hoy unos 78) y **3 radios o menos** (hoy 18).
- **SC-004**: En Peso y Forma **ningún gráfico** tiene dos escalas sobre un solo eje ni etiquetas de eje fuera del rango plausible (hoy 3 gráficos afectados).
- **SC-005**: A 375 px, cambiar a cualquier pestaña principal cuesta **1 toque** (hoy 2) y la pestaña activa se ve siempre (hoy nunca).
- **SC-006**: A 375 px, lo fijo en pantalla ocupa **como mucho el 15 %** de la altura en todas las pestañas (hoy 23 % en Actividad).
- **SC-007**: A 375 px, **0 tablas** con scroll horizontal y **0 tarjetas** con scroll interior (hoy 3 y 2).
- **SC-008**: A 375 px, Nutrición, Forma y Plan miden **al menos un 30 % menos** que en esta revisión, sin perder información (accesible al desplegar).
- **SC-009**: A 375 px, **0 controles** con zona táctil menor de 44 × 44 px (hoy hasta 36 en una pestaña).
- **SC-010**: **0 emojis** usados como icono de interfaz y **0 nombres** de tipo de actividad en inglés.
- **SC-011**: En Hoy el título de la sesión aparece **1 vez** (hoy 3) y en Resumen cada alerta **1 vez**.
- **SC-012**: `comprobar.py coherencia` y `comprobar.py specs` en OK, la generación (`build_dashboard.py`, sin sincronizar) en OK y la consola del navegador sin errores con el programa local abierto.

## Supuestos

- **Fases**: la implementación puede entregarse en fases dentro de esta spec, por prioridad (P1: legibilidad, gráficos y navegación móvil; P2: sistema visual y contenido; P3: acabado), cada una verificable por separado.
- **Tipografía**: por defecto se declara una pila de sistema bien ordenada en lugar de Inter; incluir una fuente embebida queda como alternativa si el usuario la prefiere (aumenta el tamaño del HTML).
- **Pestañas principales en móvil**: por defecto Hoy, Agenda, Plan y Resumen en la barra inferior, y el resto en «Más»; se ajusta en la aprobación si el usuario usa otras más.
- **App nativa (Kotlin)**: esta spec cambia el aspecto, no el contenido de las tarjetas; los cambios que quitan o fusionan contenido (FR-015, FR-016) se reflejan en `android/paridad.json` según el principio VI, y el restyling de la app nativa queda como pendiente aparte (P1). La APK de Cordova recibe la mejora por ser el mismo HTML. El reloj no se toca.
- **Sin cambio de datos**: ningún cálculo, umbral ni texto del plan cambia; si al rediseñar aparece un texto del plan que confunde, se propone aparte (regla `coherencia.md`).
- Las cifras de «hoy» en los criterios son de esta revisión (dashboard generado el 2026-12-07) y sirven de línea base; la comprobación automática del SC-001 se añadirá a la verificación en navegador existente.

## Datos sensibles *(obligatorio)*

- No toca datos personales ni su tratamiento: solo su presentación.
- La revisión se hizo sobre el dashboard local; en esta spec no hay valores de salud, peso ni entrenamiento, solo la lógica y el aspecto de cada hallazgo. Las capturas no se guardan en el repositorio.
- La comprobación automática de diseño (SC-001) mide colores, tamaños y medidas de la página; no DEBE registrar ni guardar los textos o valores que lee.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Llevar el mismo juego de tokens, iconos y colores de estado a la app nativa (Kotlin + Compose) | Supuestos (principio VI) | media | pendiente |
| P2 | Añadir la comprobación de diseño (contraste, tamaños, objetivos táctiles) a la integración continua de la spec 0085 | SC-001 | media | pendiente |
| P3 | Revisar Notas y Nutrición con el programa local abierto (estado con datos), que en esta revisión solo se vieron en estado de error | Cómo se hizo la revisión | alta | hecho (spec 0087, T037) |
| P4 | Descripción accesible del «Calendario de actividad» de Actividad (mapa de calor sin texto alternativo por día) | Revisión de Actividad | baja | hecho (spec 0087, T014) |
| P5 | Revisar los textos del plan que se leen como titular (ritmos de referencia, claves del plan) con su autor, por si conviene acortarlos en Supabase | H-M6 | baja | pendiente |
| P6 | Alinear la barra inferior de la app nativa con la de la web (Hoy, Agenda, Plan, Resumen y «Más»); hoy la nativa lleva Forma y Actividad en lugar de Plan y Resumen | T016 | media | pendiente |
| P7 | El gráfico de peso de Nutrición dibuja la meta con un valor fijo en el código en lugar de sacarlo de `textos.objetivo` (regla de coherencia) | Revisión de T014 | media | pendiente |
| P8 | Decimales con punto en lugar de coma en el calendario del Plan (km de cada día) y en «Números clave» de Resumen (km del plan de la semana) | Revisión de T016 | baja | hecho (spec 0087, T032) |
| P9 | La tabla «Series» de la ficha de fuerza enseña los nombres de ejercicio de Garmin en inglés y el peso con punto decimal | Revisión de T022 | baja | pendiente |

## Registro de cambios de la spec

- 2026-12-07 — creada como borrador tras revisar las 10 pestañas en escritorio y a 375 px, en claro y oscuro, y el código de la interfaz.
- 2026-12-07 — el usuario aprueba la spec, con las decisiones por defecto de «Supuestos» (fuentes del sistema, barra inferior con Hoy, Agenda, Plan y Resumen, entrega por fases y app nativa como pendiente aparte).
- 2026-12-07 — el propietario aprueba el plan y autoriza generar las tareas.
- 2026-12-07 — Claude Code recibe la transferencia de Codex (`comprobar.py transferencia` en OK) y empieza la implementación por T001.
- 2026-12-07 — implementación de T001–T032 verificada tarea a tarea. Fuera de las tareas: radios y sombras migrados a los tokens (SC-003 no se cumplía al cierre) y, al revisar Notas y Nutrición con datos (P3), controles de la agenda de comidas a 44 px y el tipo de día con contraste AA. Resueltos P3, P4 y P8; quedan pendientes P1 (tokens en la app nativa), P2 (comprobación de diseño en CI), P5, P6, P7 y P9.
- 2026-12-07 — cerrada.
