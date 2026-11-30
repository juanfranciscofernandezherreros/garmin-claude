# 0062 — Días de club en lila (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-30
- **Tipo:** funcionalidad
- **Afecta a:** calendario de la pestaña Plan (web, APK y app nativa)
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Los días de entrenamiento con el club se ven igual que el resto de sesiones de calidad y es fácil pasarlos por alto.

## Objetivo

En el calendario del plan, cada día de club se distingue de un vistazo con un lila fuerte.

## Alcance

**Incluye:**
- La casilla entera del día de club: borde grueso lila fuerte, la sesión con fondo lila y texto blanco, y la palabra «CLUB».
- Una entrada «Club» en la leyenda del calendario.
- Web, APK (mismo HTML) y app nativa. Se ve igual en tema claro y oscuro.

**No incluye:**
- Las pestañas Hoy y Agenda.
- El reloj (Connect IQ).
- Cambios en las sesiones del plan.

## Criterios de aceptación

- [x] CA1 — Todo día del plan cuyo título contiene «club» sale en lila en el calendario; los demás no cambian.
- [x] CA2 — La casilla sigue en lila aunque el día sea hoy, esté seleccionado o ya tenga la actividad hecha, y se siguen viendo esas marcas.
- [x] CA3 — La leyenda del calendario explica el color.
- [x] CA4 — En escritorio y a 375 px, en claro y oscuro: texto legible, sin errores de consola ni scroll horizontal.
- [x] CA5 — La app nativa marca los mismos días (`comprobar.py android` en OK).
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- Una sola regla en `ui/plan.js` (`esClub`): el título del día contiene «club». La usan `renderCal()` de `build_dashboard.py` y, a través de `ui/exportar_app.js`, `CalendarioMes` de `PlanPantalla.kt`.
- Estilo de la casilla en el CSS de `build_dashboard.py`.
- Descartado: añadir una marca a cada día en Supabase; habría que acordarse de ponerla en cada cambio del plan. Descartado: mirar el texto de los pasos, porque el test VAM menciona el club sin ser día de club.

## Riesgos y datos sensibles

- Un día de club sin «club» en el título no se marcaría. Sin datos de salud nuevos.

## Verificación

- Generación con `plan`, `dashboard`, `navegador` y `android` en OK; revisión del calendario en el navegador, mes a mes, en escritorio y a 375 px.
- La app nativa no se compila salvo que se pida.

## Registro de cambios de la spec

- 2026-11-30 — creada.
- 2026-11-30 — aprobada por el usuario, implementada y verificada. `datos.json` pasa al formato 14 y se ajusta el texto «Semana tipo».
