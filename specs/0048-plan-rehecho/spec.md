# 0048 — Plan rehecho: un objetivo, calidad visible y carga controlada (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-28
- **Tipo:** funcionalidad
- **Afecta a:** `ui/plan.js` (semana tipo y objetivo), `build_dashboard.py` (texto de Forma), `comprobar.py` (campo `calidad`), plan en Supabase (semanas, series, ritmos y textos)
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

El análisis del plan encontró: cuatro objetivos distintos para la media; un umbral más lento que el ritmo de carrera buscado; las series de los miércoles ocultas como «Club: pendiente»; un pico de volumen por debajo de lo que el usuario ya hizo; hasta cuatro días exigentes por semana con poco sueño; y días con km poco razonables.

## Objetivo

Un plan con un solo objetivo y ritmos coherentes, sesiones de calidad visibles con sus km reales, un pico de 40–42 km con 4 días de carrera y como máximo 3 días exigentes por semana.

## Alcance

**Incluye:**
- Objetivo de la media: 2:10 (6:10 /km), que se revisa tras Alcobendas y el test VAM.
- Ritmos: rodaje y larga 6:45–7:15, media 6:10, umbral 5:50–6:00, 10K 5:40–5:50.
- Los miércoles muestran la sesión del plan. Campo nuevo y opcional `calidad` en cada semana: km de esa sesión.
- Totales y tiradas nuevos; pico de 42 km.
- Lunes: funcional suave en las semanas normales.
- Textos fijos de la pestaña Plan al día.

**No incluye:**
- Los ritmos definitivos, tras el test VAM (0047/B1).
- Comprobar el sensor de pulso (B1).

## Criterios de aceptación

- [x] CA1 — Un solo objetivo para la media y ritmos coherentes con él.
- [x] CA2 — Los miércoles muestran la sesión del plan con sus km.
- [x] CA3 — Pico de 40–42 km con 4 días de carrera.
- [x] CA4 — Como máximo 3 días exigentes por semana.
- [x] CA5 — Los días de cada semana suman su total.
- [x] CA6 — Las comprobaciones pasan.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

Con `calidad`, la semana tipo reparte lo que queda entre martes y viernes. Sin ese campo, se mantiene el reparto anterior (spec 0047). Si el usuario va al club, su sesión se apunta en `dias`.

## Riesgos y datos sensibles

- El salto de 32 a 42 km entre las semanas del 15 y el 22 de febrero viene tras dos semanas más suaves; la semana del 1 de febrero ya tiene 40 km.
- El pulso reciente parece poco fiable: los ritmos no se basan en él.

## Verificación

Veredictos en `docs/criterios.md`.

## Registro de cambios de la spec

- 2026-11-28 — análisis y propuesta aprobados por el usuario en el chat; implementada y cerrada.
