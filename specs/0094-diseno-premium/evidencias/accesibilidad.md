# Revisión de accesibilidad (spec 0094, T040, FR-016 y SC-010)

Revisión hecha el 2026-12-09 con Edge 158.0.4370.61 y los fixtures inventados, en claro y oscuro. Se hace con `frontend/tests/visual/revision-accesibilidad.mjs`, que escribe los datos en bruto en `accesibilidad-datos.json`, y se complementa con axe (`frontend/tests/e2e/accesibilidad.spec.ts`) y con `frontend/tests/e2e/accesibilidad-manual.spec.ts`, que fija lo corregido.

> **Límite.** Claude no ha probado con un lector de pantalla real (NVDA, JAWS o Narrador); lo hizo el propietario (Narrador y Chrome) y su resultado por punto está en la tabla del final. Lo que se revisó es **lo que el navegador entrega al lector** (encabezados, regiones, nombres, roles, orden de foco). El propietario probó con Narrador y Chrome los cinco puntos del guion: todos «bien» (tabla del final).

## Resultado por criterio

| Criterio | Cómo se revisó | Resultado |
|---|---|---|
| Idioma, regiones y encabezados | Cada pestaña: `lang="es"`, un `main`, `nav` con nombre («Secciones» y «Navegación móvil»), un solo `h1` y niveles sin saltos | **Corregido y superado.** Encontrados saltos h1→h3 en Hoy (tarjetas de indicadores) y en Agenda (días); ahora son h2. Hoy: 0 saltos; las diez pestañas: 0 saltos |
| Nombres accesibles | 686 controles interactivos (enlaces, botones, campos, resúmenes) de las diez pestañas y dos temas | Superado: 0 sin nombre; 14 campos, 0 sin etiqueta |
| Teclado | Recorrido con Tab desde el principio de cada pestaña (de 16 a 40 paradas cada una) | Superado: orden lógico y sin trampas de foco en las pantallas revisadas. Enlace «Saltar al contenido» el primero |
| Foco visible | Anillo de foco (`outline` o sombra) en cada parada, claro y oscuro | **Corregido y superado.** El campo de fecha de Notas (con día, mes y año) no mostraba anillo en todas las partes: se añadió `input:focus` con el mismo anillo |
| Diálogo (fichas) | Se abre con Enter, el foco entra, Tab no sale, Escape cierra | **Corregido y superado.** Faltaba `aria-modal` y, al cerrar, el foco se perdía en `body`; ahora se devuelve a quien abrió la ficha o, si ya no está, a `main` |
| Movimiento reducido | `prefers-reduced-motion: reduce`: animaciones activas | Superado: 0 y la regla global está en `theme.css` |
| Gráficas | 32 gráficas con `role="img"` y `aria-label`; cada una con «Ver datos en tabla» | Superado: 0 sin tabla |
| Contraste y estados | axe en claro y oscuro (`accesibilidad.spec.ts`) y `contraste.test.ts` | Superado: sin infracciones |
| Reflujo | Anchura de 320 px en las diez pestañas | Superado: 0 px de scroll horizontal en todas |
| Tamaño táctil (WCAG 2.2, 2.5.8: 24 px) | 375 px; controles de menos de 24 px | **Corregido y superado con una excepción.** Enlaces y botones de texto de Hoy y Forma pasan a 24 px como mínimo. Quedan las celdas del calendario de actividad (14 × 14 px): cada día con actividad también está en la lista de debajo con botones grandes (excepción «control equivalente») |
| Tooltips | Las celdas llevan `title` y `aria-label` con el mismo texto | Superado |
| **Lector de pantalla real** | El propietario, con el guion de abajo | **Superado según el propietario (Narrador y Chrome, 2026-12-09): los cinco puntos «bien»** (tabla del final). No lo ejecutó Claude |

## Árbol de accesibilidad (lo que recibe un lector de pantalla)
`frontend/tests/visual/arbol-accesibilidad.mjs` vuelca el árbol de accesibilidad del navegador (CDP `Accessibility.getFullAXTree`) en `arbol-accesibilidad.json`:
- Las diez pestañas tienen `banner`, `main`, `complementary` y `navigation: Secciones`; las gráficas y bloques clave son `region` con nombre (por ejemplo «Calendario de actividad» o «Predicción de carrera por distancia»); Nutrición y Notas exponen su `form`.
- 0 botones, enlaces, campos o imágenes sin nombre en las diez pestañas.
- La ficha de una sesión es un `dialog` modal con su título como nombre.
- En móvil, el botón del menú pasa de «Abrir el menú» (`expanded=false`) a «Cerrar el menú» (`expanded=true`) y la navegación se llama «Navegación móvil».

Es la misma información que usa un lector, pero **no sustituye** oírlo: el orden de lectura, la verbosidad y los anuncios en vivo solo se juzgan con uno real.

## Cambios de producto (solo `frontend/`)
`KpiCard.tsx` y `AgendaPage.tsx` (h3 → h2), `Drawer.tsx` (`aria-modal` y devolución del foco), `AppLayout.tsx` (`main` enfocable por programa), `theme.css` (anillo en campos), `HoyPage.tsx` y `Marcas.tsx` (altura mínima de 24 px).

## Guion para cerrar el lector de pantalla (propietario o auditor)
Con Narrador (Win + Ctrl + Intro) o NVDA, en `http://127.0.0.1:5180` o con el HTML sin conexión:
1. Hoy: ¿lee los seis indicadores con su valor y unidad, y «Semana actual» día a día?
2. Menú: ¿anuncia «Secciones» y la página actual? En móvil, «Más» ¿anuncia expandido o contraído?
3. Agenda: abrir una ficha con Enter; ¿anuncia el diálogo y su título? Al cerrar con Escape, ¿vuelve al botón?
4. Una gráfica de Forma: ¿lee su descripción y encuentra «Ver datos en tabla»?
5. Notas: ¿lee las etiquetas de los campos y el aviso de error si falla guardar?

### Resultado de la prueba con lector real (propietario, Narrador y Chrome)
| Punto | Lector y navegador | Resultado (bien / dudoso / mal) | Qué se oyó o falló |
|---|---|---|---|
| 1. Hoy | Narrador y Chrome | Bien | Respuesta del propietario (2026-12-09) a la pregunta del guion; sin comentario adicional |
| 2. Menú | Narrador y Chrome | Bien | Respuesta del propietario (2026-12-09) a la pregunta del guion; sin comentario adicional |
| 3. Ficha en Agenda | Narrador y Chrome | Bien | Respuesta del propietario (2026-12-09) a la pregunta del guion; sin comentario adicional |
| 4. Gráfica de Forma | Narrador y Chrome | Bien | Respuesta del propietario (2026-12-09) a la pregunta del guion; sin comentario adicional |
| 5. Notas | Narrador y Chrome | Bien | Respuesta del propietario (2026-12-09) a la pregunta del guion; sin comentario adicional |

Tabla completa por el propietario el 2026-12-09 (respuestas dadas a Claude en la conversación; sin fallos). T040 y P6 cerrados con este registro. Es testimonio del propietario, no una grabación.
