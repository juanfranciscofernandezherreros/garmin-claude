# 0029 — Actividad y Agenda más cortas, y menú desplegable opaco (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-25
- **Tipo:** funcionalidad
- **Afecta a:** `build_dashboard.py` (`renderLs`, `renderAg`, CSS del navbar y de la Agenda)
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

En el móvil, Actividad mide unas 16 pantallas porque pinta las 150 actividades seguidas, y la Agenda unas 8 porque abre 30 días con su tarjeta cada uno. Además, al abrir el menú ☰ el fondo semitransparente de la barra deja ver el contenido de detrás y los nombres se leen peor.

## Objetivo

Que Actividad y Agenda enseñen primero lo reciente y dejen el resto a un toque, y que el menú desplegado se lea con claridad.

## Alcance

**Incluye:**
- **Actividad:** la lista muestra las 20 primeras según el orden y la búsqueda elegidos, con un botón «Ver 20 más (quedan N)». Al cambiar el orden, la búsqueda, el periodo o el tipo, vuelve a mostrar 20. Los totales, el volumen semanal, el reparto por tipo y el calendario no cambian (el calendario ya es una franja de 7 filas que en el móvil se desplaza en horizontal hasta hoy).
- **Agenda:** la semana actual y la anterior se ven abiertas como hoy. Las semanas más antiguas salen plegadas: solo su cabecera («Semana del … al …» y los km) y, al tocarla, se despliegan sus días. El botón «Ver 30 días más» se mantiene y añade más semanas plegadas. La franja de «Próximos días» sigue bajo hoy.
- **Menú ☰:** con el menú abierto, la barra superior tiene fondo opaco (`var(--bg)`) sin transparencia, en tema claro y oscuro.

**No incluye:**
- Las mejoras 4 a 6 propuestas (Hoy, Resumen, acabados): van al backlog (B1).
- Cambiar datos, textos del entrenador o el veredicto de cada día de la Agenda.
- La APK (sigue en 0026/B1).

## Criterios de aceptación

- [x] CA1 — Actividad, sin búsqueda y con «Todo»: 20 actividades en la lista y el botón «Ver 20 más (quedan N)» con N correcto; al pulsarlo hay 40, y así hasta que no quedan y el botón desaparece.
- [x] CA2 — Al buscar, cambiar el orden, el periodo o el tipo, la lista vuelve a 20 (o menos si hay menos resultados) y el recuento del botón se ajusta.
- [x] CA3 — En 375 px, Actividad pasa de ~16,6 a menos de 6 pantallas de alto.
- [x] CA4 — Agenda: la semana actual y la anterior abiertas; las más antiguas plegadas con su cabecera y km visibles; al tocar una cabecera se ven sus días y al volver a tocarla se pliegan.
- [x] CA5 — En 375 px, la Agenda pasa de ~8 a menos de 4 pantallas de alto; «Ver 30 días más» sigue funcionando.
- [x] CA6 — Con el menú ☰ abierto (768 y 375 px), el fondo de la barra es opaco en tema claro y oscuro.
- [x] CA7 — Sin scroll horizontal, la ficha de una actividad se abre desde la lista y desde la Agenda, y `comprobar.py navegador` sin errores.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- `renderLs()`: nuevo `st.lsn` (20 por defecto); `list()` pinta `L.slice(0, st.lsn)` y el botón «Ver 20 más» si quedan. Buscar y ordenar ponen `st.lsn = 20`; también `renderLs()` cuando lo llama un cambio de periodo o tipo.
- `renderAg()`: cada semana se envuelve en `<details class="agwk">` con la cabecera `.agw` en `<summary>`. Las dos semanas más recientes llevan `open`. CSS para que la cabecera se vea como ahora con un indicador ▸/▾.
- CSS: `header.topbar.open{background:var(--bg);backdrop-filter:none}`.
- Alternativa descartada: scroll infinito en Actividad. Un botón es más predecible y no carga trabajo al bajar.

## Riesgos y datos sensibles

- `ui/mobile.js` envuelve tablas y retoca el calendario por `MutationObserver`; la lista y la Agenda no usan tablas, no le afecta.
- `comprobar.py navegador` revisa que cada pestaña tenga contenido: lo sigue teniendo.
- Sin datos personales en la spec.

## Verificación

- CA1–CA5: navegador interno en 1280 y 375 px, contando elementos `.act` y `details`, pulsando los botones y midiendo `scrollHeight / innerHeight`.
- CA6: estilo calculado de la barra con el menú abierto, en claro y oscuro.
- CA7: `comprobar.py navegador` y apertura de fichas.

## Registro de cambios de la spec

- 2026-11-25 — creada.
- 2026-11-25 — aprobada por el usuario; en curso.
- 2026-11-25 — cerrada: criterios verificados y backlog revisado.
