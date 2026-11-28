# 0047 — Reparto de los km de la semana entre los días (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-28
- **Tipo:** funcionalidad
- **Afecta a:** semana tipo en `ui/plan.js` y los días del 30/11 al 02/12 del plan
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

La semana tipo dejaba a 0 km el miércoles del club y en dos semanas ponía bici en lugar de la tirada, así que los días no sumaban el total semanal.

## Objetivo

Que cada semana, hasta la media, sus días sumen el total del plan, con 4 días de carrera desde el 21 de diciembre.

## Alcance

**Incluye:**
- El miércoles recibe los km que quedan.
- De la semana 6 a la 18 sin carrera, un rodaje corto el viernes (Pilates queda como opcional). En las semanas con carrera ya hay cuatro salidas.
- Si la semana tiene tirada, el sábado es la tirada.
- Semana del 30/11: lunes 8 km (estimación de la hora de rodaje), martes descanso y miércoles 3 km.

**No incluye:** cambiar totales o tiradas; ritmos (se revisan tras el test VAM).

## Criterios de aceptación

- [x] CA1 — De la semana del 30/11 a la de la media, los km de los días suman el total semanal.
- [x] CA2 — Desde la semana del 21/12 hay 4 días de carrera.
- [x] CA3 — Una semana con tirada la conserva aunque antes tocara bici.
- [x] CA4 — Las comprobaciones pasan y la app nativa compila.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

Un cambio en `dayPlan()`; la web y la app nativa lo comparten. Alternativa descartada: una entrada por día en el plan para cada semana.

## Riesgos y datos sensibles

La semana del 30/11 deja solo 3 km para el club: si la sesión es más larga, el total sube.

## Verificación

Veredictos en `docs/criterios.md`.

## Registro de cambios de la spec

- 2026-11-28 — el usuario pidió repartir los km; implementada y cerrada.
