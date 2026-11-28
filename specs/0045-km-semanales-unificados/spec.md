# 0045 — Los mismos km previstos en todas las pestañas (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-28
- **Tipo:** corrección
- **Afecta a:** `ui/plan.js`, `ui/agenda.js`, `build_dashboard.py`, `android/` y la semana 1 del plan
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

El Resumen usaba el total semanal del plan y las demás pestañas sumaban los km de cada día; no coincidían.

## Objetivo

Un solo número de km previstos por semana en todo el dashboard y las apps.

## Alcance

**Incluye:**
- Usar el total semanal del plan (`semanas[].km`) en todas partes. Fuera de las semanas del plan se suman los días.
- Corregir la semana del 23 al 29 de noviembre a 20 km con tirada de 12, el ajuste que no había llegado a Supabase.

**No incluye:**
- Cambiar los km de cada sesión ni los totales de otras semanas (B1).

## Criterios de aceptación

- [x] CA1 — Todas las pestañas muestran los mismos km previstos por semana.
- [x] CA2 — La app nativa usa la misma regla.
- [x] CA3 — Esta semana queda en 20 km con tirada de 12.
- [x] CA4 — Sin errores ni scroll horizontal en móvil.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

`kmPlanSemana()` en `ui/plan.js` es la regla común.

## Riesgos y datos sensibles

La suma de las sesiones de una semana puede no llegar al total: no todas tienen km apuntados.

## Verificación

Veredictos en `docs/criterios.md`.

## Registro de cambios de la spec

- 2026-11-28 — el usuario eligió unificar con el total semanal; implementada y cerrada.
