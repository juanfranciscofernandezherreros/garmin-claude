# 0028 — Navbar con botón ☰ desplegable en pantallas estrechas (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-25
- **Tipo:** corrección
- **Afecta a:** `build_dashboard.py` (cabecera, CSS y JS del menú)
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Pediste un navbar que en pantallas estrechas se abra con el botón ☰ al hacer clic. En la spec 0027, al quitar los iconos, también se quitó el ☰, y en el móvil los 7 enlaces quedaron siempre a la vista en una fila apretada.

## Objetivo

Navbar normal, fijo arriba, solo con texto. En ordenador los enlaces van en línea. Cuando la pantalla se estrecha aparece el botón ☰, que al hacer clic despliega el menú hacia abajo.

## Alcance

**Incluye:**
- Ordenador (≥ 992 px): marca, 7 enlaces de texto y tema en una línea, con la activa subrayada (como en la 0027).
- Pantalla estrecha (< 992 px): marca, tema y botón ☰. Al hacer clic se despliega debajo la lista de secciones en vertical, solo texto, con la activa resaltada. Se cierra al elegir una sección, al hacer clic fuera, con Escape o al volver a pulsar ☰ (el icono cambia a ✕).
- `aria-controls` y `aria-expanded` en ☰ y `aria-current="page"` en la activa.
- Sin iconos y sin barra inferior.

**No incluye:**
- Nombres o contenido de las pestañas.
- La APK (sigue en 0026/B1).

## Criterios de aceptación

- [x] CA1 — En 1280 y 1000 px no hay ☰ y los 7 enlaces van en una línea con la marca y el tema.
- [x] CA2 — En 768 y 375 px los enlaces están ocultos y se ve ☰; al hacer clic se ven las 7 secciones en vertical, solo texto.
- [x] CA3 — Al elegir una sección cambia de pestaña y el menú se cierra; también se cierra con clic fuera, con Escape y con ☰; `aria-expanded` sigue el estado.
- [x] CA4 — La barra sigue fija arriba tras bajar 1500 px en los cuatro anchos, sin scroll horizontal, sin iconos y sin barra inferior.
- [x] CA5 — Tema claro y oscuro correctos; `comprobar.py navegador` sin errores.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- `build_dashboard.py`: botón `#navtg` (☰ y ✕ en SVG) tras el tema; función `navMenu(abrir)` que pone la clase `open` en `header.topbar` y `aria-expanded`; cierre al elegir, con clic fuera y con Escape. CSS: bajo 992 px, `#tabs` oculto y, con `open`, en columna a todo el ancho.
- Se reutiliza el diseño del ☰ de la spec 0026, sin iconos en los enlaces.

## Riesgos y datos sensibles

- `comprobar.py` lee los botones de `#tabs` por `data-t`; no cambian.
- Sin datos personales en la spec.

## Verificación

- Navegador interno en 1280, 1000, 768 y 375 px con clics en ☰ y en las secciones, Escape y clic fuera; tema oscuro; `comprobar.py navegador`.

## Registro de cambios de la spec

- 2026-11-25 — creada a partir del mensaje del usuario, que pedía expresamente el ☰ desplegable en responsive (mismo diseño ya aprobado en la 0026, sin iconos); en curso.
- 2026-11-25 — cerrada: criterios verificados y backlog revisado.
