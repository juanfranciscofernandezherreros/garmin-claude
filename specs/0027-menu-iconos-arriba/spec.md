# 0027 — Navbar superior único, solo texto (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-25
- **Tipo:** funcionalidad
- **Afecta a:** `build_dashboard.py` (cabecera, CSS y JS del menú), `ui/mobile.js`, `ui/mobile.css`, nombres de dos pestañas en README, ARQUITECTURA y `docs/fuente/`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Tras la spec 0026 hay dos menús en el móvil y no se parecen: el de arriba (texto o ☰) dice «Rendimiento» y «Entrenamientos», y el de abajo (iconos) dice «Forma» y «Actividad». Quieres un solo menú, arriba, con el diseño de la barra inferior.

## Objetivo

Un único menú fijo arriba, en todos los anchos, con el diseño de la antigua barra inferior: icono encima del texto corto y la sección activa con una pastilla de color detrás del icono. Las secciones se llaman Hoy, Resumen, Agenda, Forma, Actividad, Plan y Nutrición.

## Alcance

**Incluye:**
- Las pestañas `rd` y `ls` pasan a llamarse **Forma** y **Actividad** en el menú.
- Cada botón del menú: icono (los mismos SVG de la barra inferior) encima del texto; la activa en color `--ac` con la pastilla `color-mix(--ac 16 %)` detrás del icono; `hover`, foco visible y `aria-current="page"`.
- Ordenador (≥ 861 px): marca a la izquierda, los 7 botones en una sola línea y el tema a la derecha.
- Móvil (≤ 860 px): marca y tema arriba, y debajo los 7 botones repartidos a todo el ancho, siempre visibles, sin desplazar ni desplegar.
- Se quitan la barra inferior (`#bnav`) y el botón ☰ (`#navtg`, `navMenu`).
- La barra sigue fija arriba al hacer scroll. Periodo y filtros siguen bajo la barra, solo en Actividad.
- Los textos de documentación que nombran las pestañas (README, ARQUITECTURA §7, `docs/fuente/`) usan los nombres nuevos.

**No incluye:**
- Cambiar el contenido de las pestañas ni sus identificadores (`rd`, `ls`).
- Los títulos de tarjetas dentro de las pestañas (p. ej. el contador «Entrenamientos» de la lista).
- La APK (`garmin-apk`); sigue pendiente en 0026/B1.

## Criterios de aceptación

- [x] CA1 — En 1280, 1000, 768 y 375 px, tras bajar 1500 px, la barra está en `top: 0` y se ven los 7 botones.
- [x] CA2 — Los botones muestran, en orden, Hoy, Resumen, Agenda, Forma, Actividad, Plan y Nutrición, cada uno con su icono encima del texto.
- [x] CA3 — En 1280 y 1000 px, marca, 7 botones y tema en una sola línea; en 768 y 375 px los 7 botones en una fila a todo el ancho, sin texto cortado y sin scroll horizontal en la página.
- [x] CA4 — No existen `#bnav` ni `#navtg` en la página.
- [x] CA5 — La activa tiene la pastilla y `aria-current="page"`; al cambiar de sección cambia la pastilla; el foco se ve con el tabulador.
- [x] CA6 — Periodo y filtros solo en Actividad y funcionando; ficha de un día entera con «atrás» visible.
- [x] CA7 — Tema claro y oscuro correctos; `comprobar.py navegador` sin errores.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- `build_dashboard.py`: textos de los botones `rd` y `ls`; se quita `#navtg` y `navMenu`; el CSS del menú pasa a botones en columna (icono 22 px en una pastilla de 52×28 px y texto de 11,5 px), con el mismo aspecto que tenía `#bnav`.
- `ui/mobile.js`: deja de crear `#bnav`; mantiene la inserción de iconos en `#tabs`.
- `ui/mobile.css`: quita los estilos de `#bnav` y el hueco inferior (`--nav-h`); en ≤ 860 px los botones `flex: 1`.
- Sustituye a la parte de la spec 0026 que mantenía la barra inferior y el ☰.

## Riesgos y datos sensibles

- `comprobar.py` lee los botones de `#tabs` por `data-t`; no cambian.
- La APK usa `ui/mobile.*`; no se toca.
- Sin datos personales en la spec.

## Verificación

- CA1–CA6: navegador interno en los cuatro anchos, con medidas de la barra y de los botones, cambio de sección y capturas.
- CA7: `comprobar.py navegador` y tema oscuro.

## Registro de cambios de la spec

- 2026-11-25 — creada.
- 2026-11-25 — aprobada por el usuario; en curso.
- 2026-11-25 — cambiada a petición del usuario: navbar normal, sin iconos ni pastilla; la activa va subrayada. CA2 y CA5 se verifican sin iconos.
- 2026-11-25 — cerrada: criterios verificados y backlog revisado.
