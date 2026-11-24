# 0008 — Diseño: jerarquía de Hoy, densidad de la Agenda y colores de estado (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-24
- **Tipo:** funcionalidad (interfaz)
- **Resuelve:** 0003/B4 (optimizar el diseño)
- **Afecta a:** `build_dashboard.py` (CSS y JavaScript de la interfaz), `ui/mobile.css` si hace falta, `ARQUITECTURA.md` §7
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Revisión con capturas del 24/11 en escritorio y en móvil (375 px):

1. **Hoy en móvil:** las tarjetas de sesión, próxima carrera y semana ocupan toda la pantalla. La valoración de recuperación («Adelante con lo previsto»), que decide si se entrena como está previsto, queda al final y casi tapada por la barra inferior.
2. **Agenda en móvil:** un día con actividades mide 422 px. Los datos de recuperación ocupan tres filas de etiquetas. Los días futuros salen antes que hoy, así que hoy no es lo primero que se ve.
3. **Colores de estado:** para «bien», «atención» y «mal» se usan dos tonos distintos de cada uno (`#16a34a`/`#22c55e`, `#d97706`/`#eab308`, `#dc2626`/`#ef4444`), mezclados en unas 60 apariciones, y sin variante para el tema oscuro.
4. **Escritorio:** al cambiar de pestaña la página no vuelve arriba.

## Objetivo

Lo importante de cada pantalla se ve primero, la Agenda cabe más días por pantalla en el móvil y los colores de estado significan siempre lo mismo.

## Alcance

**Incluye:**
- **Hoy:** la valoración de recuperación pasa justo debajo de la sesión de hoy. «Próxima carrera» y «Esta semana» pasan a una fila compacta de dos tarjetas, también en móvil.
- **Agenda:**
  - Los datos de recuperación de cada día pasan de etiquetas en varias filas a una sola línea compacta.
  - Los días futuros pasan a una franja «Próximos días» compacta, de una línea por día, **después** de la tarjeta de hoy.
  - Hoy es lo primero de la lista.
- **Colores de estado:** cuatro variables CSS (`--ok`, `--warn`, `--bad`, `--neutral`), con su versión para el tema oscuro. Todos los usos de estado (valoraciones de la Agenda, nivel de recuperación, comparaciones verde/rojo, etiquetas) pasan a usarlas. Los colores de **tipo de actividad** (`COL`, `T`) no cambian.
- **Pestañas:** al cambiar de pestaña, la página vuelve arriba también en escritorio.

**No incluye:**
- Decimales con coma en lugar de punto (backlog B1).
- Marcas redondas en el eje de la gráfica de sueño (backlog B2).
- Cambiar textos, cálculos o datos.
- Rendimiento, Entrenamientos, Plan y Nutrición, salvo que usen colores de estado.

## Criterios de aceptación

- [x] CA1 — En móvil (375 × 812), la valoración de recuperación de Hoy se ve entera sin desplazar la página.
- [x] CA2 — En móvil, «Próxima carrera» y «Esta semana» están en la misma fila.
- [x] CA3 — En la Agenda en móvil, la tarjeta del 23/11 mide al menos un 25 % menos que hoy (422 px → 316 px o menos) y conserva todos sus datos.
- [x] CA4 — En la Agenda, la tarjeta de hoy es la primera, y los días futuros están en una franja compacta debajo de ella.
- [x] CA5 — Los tonos de estado verde, ámbar y rojo solo aparecen en la definición de las variables `--ok`, `--warn` y `--bad` (y en los mapas de tipo de actividad y en los colores de las series de las gráficas, que no son de estado). Comprobado con búsqueda.
- [x] CA6 — Las variables tienen versión para el tema oscuro, y el dashboard se ve bien en los dos temas (capturas).
- [x] CA7 — Al cambiar de pestaña en escritorio, la página vuelve arriba.
- [x] CA8 — Ningún dato desaparece: el texto visible de cada tarjeta de la Agenda contiene los mismos valores que antes (sueño, VFC, FC, Body Battery, estrés, pasos, actividades y resumen).
- [x] CA9 — `comprobar.py dashboard` pasa, no hay errores de consola y no hay desplazamiento horizontal en móvil.
- [x] CA10 — `0003/B4` queda `hecho (spec 0008, Tn)`.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Diseño

- **Variables de estado:**

  | Variable | Claro | Oscuro | Uso |
  |---|---|---|---|
  | `--ok` | `#16a34a` | `#22c55e` | Cumplido, bien recuperado, mejora |
  | `--warn` | `#d97706` | `#eab308` | Más intenso, más corto, atención |
  | `--bad` | `#dc2626` | `#ef4444` | No hecho, rebaja, empeora |
  | `--neutral` | `#94a3b8` | `#94a3b8` | Descanso, próximo, sin datos |

  En el JavaScript, donde hoy hay un color fijo de estado, se usa `var(--ok)`, etc. Para los fondos suaves que hoy se hacen añadiendo `1f` al color, se usa `color-mix(in srgb, var(--ok) 12%, transparent)`.
- **Antes y después:** capturas en móvil y en escritorio, en los dos temas, de Hoy y Agenda. Se guarda además el texto de cada tarjeta de la Agenda para comprobar CA8.

## Riesgos y datos sensibles

- **`color-mix`:** necesita un navegador reciente. Chrome y Edge actuales lo soportan, y el CSS del dashboard ya lo usa en la cabecera.
- **Perder datos al compactar:** lo cubre CA8.
- Las capturas contienen datos personales: se guardan solo en el scratchpad y no se suben.

## Verificación

- CA1–CA4, CA7: medidas en el navegador (posición y alto de cada tarjeta) y capturas.
- CA5: búsqueda de los seis tonos en `build_dashboard.py` y `ui/`.
- CA6: capturas en tema oscuro.
- CA8: texto de cada tarjeta de la Agenda antes y después.
- CA9: `comprobar.py dashboard`, consola y `scrollWidth`.

## Registro de cambios de la spec

- 2026-11-24 — creada (borrador).
- 2026-11-24 — aprobada e implementada. La primera medida de la tarjeta del 23/11 dio 363 px (no cumplía CA3); se ajustó la densidad en `ui/mobile.css` hasta 310 px.
- 2026-11-24 — aclaración aprobada por el usuario durante T2: los colores de las series de las gráficas (línea de FC, zonas de pulso, fases del plan, línea del peso objetivo) no son de estado y se quedan como están. CA5 lo recoge.
- 2026-11-24 — cerrada. CA1–CA10 y CA-cierre verificados en móvil y escritorio, temas claro y oscuro.
