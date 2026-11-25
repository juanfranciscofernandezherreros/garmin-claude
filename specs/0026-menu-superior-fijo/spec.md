# 0026 — Navbar superior fijo y desplegable (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-25
- **Tipo:** funcionalidad
- **Afecta a:** `build_dashboard.py` (cabecera, CSS y `setTab`), `ui/mobile.css`, `ui/mobile.js`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

El menú de arriba no parece el de una aplicación profesional. En ordenador las pestañas son botones dentro de una cápsula. Entre 860 y 1100 px bajan a una segunda línea descolocada. En el móvil desaparece de arriba y solo queda la barra inferior.

## Objetivo

Un navbar clásico, como el de Bootstrap 5, fijo arriba al hacer scroll. En ordenador los enlaces van en línea. En tableta y móvil hay un botón ☰ que despliega la lista de secciones. La barra inferior del móvil se mantiene.

## Alcance

**Incluye:**
- Barra superior fija (siempre visible al hacer scroll) en todos los anchos, con fondo translúcido, borde inferior y sombra suave al bajar.
- Ordenador (≥ 992 px, el `navbar-expand-lg` de Bootstrap): marca a la izquierda, enlaces de texto en línea y tema a la derecha, en una sola línea. La activa, en color `--ac` y subrayada.
- Tableta y móvil (< 992 px): marca, tema y botón ☰. Al pulsarlo se despliega debajo la lista de secciones en vertical, con icono y texto y la activa resaltada. Se cierra al elegir una sección, al tocar fuera, con Escape o al volver a pulsar ☰.
- Accesibilidad: `aria-expanded` y `aria-controls` en ☰, `aria-current="page"` en la activa, foco visible con teclado.
- La barra inferior del móvil (`#bnav`, ≤ 860 px) se mantiene como estaba y sigue sincronizada con la sección activa.
- El selector de periodo y los filtros de Entrenamientos siguen debajo del menú, también fijos, solo en esa pestaña.
- El contenido no queda tapado por la barra y la ficha de un día (`#drc`) se sigue viendo entera, con su botón «atrás».
- Tema claro y oscuro con las variables CSS, sin recursos externos: Bootstrap no se carga (el dashboard funciona sin internet); se reproduce su comportamiento con CSS y JS propios.

**No incluye:**
- Cambiar el contenido de las pestañas ni sus nombres.
- Sincronizar o recompilar la APK (`garmin-apk`), que usa los mismos `ui/mobile.*`. Se hará solo si lo pides.

## Criterios de aceptación

- [x] CA1 — En 1280, 1000, 768 y 375 px, tras bajar 1500 px, la barra está en `top: 0` y sigue visible.
- [x] CA2 — En 1280 y 1000 px la marca, los 7 enlaces y el tema caben en una sola línea, sin scroll y sin botón ☰.
- [x] CA3 — En 768 y 375 px los enlaces están ocultos y hay botón ☰; al pulsarlo se ven las 7 secciones en vertical; al elegir una, cambia la sección y el menú se cierra; también se cierra tocando fuera y con Escape. La página no tiene scroll horizontal.
- [x] CA4 — En 375 px la barra inferior sigue visible, con 7 botones, y marca la misma sección que el navbar.
- [x] CA5 — La activa tiene `aria-current="page"`; ☰ tiene `aria-expanded` correcto; el foco se ve con el tabulador.
- [x] CA6 — Ninguna tarjeta queda tapada por la barra al cargar ni al cambiar de sección, y la ficha de un día se abre entera con su botón «atrás» visible.
- [x] CA7 — El selector de periodo y los filtros solo aparecen en Entrenamientos y siguen funcionando.
- [x] CA8 — Tema claro y oscuro correctos; `comprobar.py navegador` y `verificar-dashboard` sin errores.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- `build_dashboard.py`: cabecera `header.topbar` con `.brand`, `#tabs` (enlaces), `#theme` y el botón `#navtg` (☰), y una segunda fila `.sub` con `#rng` y `#chips`. `setTab()` pone `aria-current`. Un manejador abre y cierra el menú con la clase `open` en la cabecera.
- CSS: barra `position: sticky; top: 0` (equivale a fija arriba sin calcular un hueco para el contenido). Por debajo de 992 px, `#tabs` se oculta y con `open` se muestra en columna a todo el ancho.
- `ui/mobile.js`: sigue creando `#bnav` y además pone el icono a cada enlace de `#tabs` (se ve en el menú desplegado).
- `ui/mobile.css`: conserva `#bnav` y deja de ocultar `#tabs`.
- Primera versión aprobada (fila de pestañas deslizable y sin barra inferior): descartada por el usuario; prefiere el navbar desplegable de siempre y conservar la barra inferior.

## Riesgos y datos sensibles

- La APK usa `ui/mobile.*`: si se recompila sin revisar, cambia también allí. No se toca sin que lo pidas.
- El botón «atrás» de Android y `#bnav` en `mobile.js` usan `#tabs`: se conserva el id y su HTML (`comprobar.py` lo lee).
- Sin datos personales en la spec.

## Verificación

- CA1–CA7: navegador interno en 1280, 1000, 768 y 375 px, con `getBoundingClientRect()` de la barra, `scrollWidth` de la página, clics en ☰ y en las secciones, y capturas.
- CA8: `comprobar.py navegador` y skill `verificar-dashboard`, también con tema oscuro.

## Registro de cambios de la spec

- 2026-11-25 — creada.
- 2026-11-25 — aprobada por el usuario (fila deslizable arriba en el móvil); en curso.
- 2026-11-25 — cambiada a petición del usuario: navbar desplegable con ☰ (estilo Bootstrap 5) y se mantiene la barra inferior. Criterios rehechos.
- 2026-11-25 — cerrada: criterios verificados y backlog revisado.
