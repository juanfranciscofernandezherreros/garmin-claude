# 0043 — La tarjeta de Hoy pasa a la sesión de mañana (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-28
- **Tipo:** funcionalidad
- **Afecta a:** primera tarjeta de Hoy (dashboard y app nativa): `ui/plan.js`, `build_dashboard.py`, `ui/exportar_app.js`, `android/`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Con el entrenamiento de hoy ya hecho, la pestaña Hoy lo seguía mostrando como pendiente. El cambio que lo resolvía se había hecho en otra rama que no llegó a `main` (allí, las specs «0037 — Hoy pasa a la sesión siguiente» y «0038 — Hoy hecho muestra todas las sesiones»).

## Objetivo

Traer ese comportamiento a `main`, adaptado a los datos en Supabase.

## Alcance

**Incluye:**
- Con lo de hoy hecho, la primera tarjeta enseña la sesión de mañana, aunque sea descanso.
- «Hoy hecho» con todas las actividades de hoy y un enlace al plan de hoy.
- El mismo cambio en la app nativa.

**No incluye:**
- Saltar los días de descanso hasta el siguiente entrenamiento (B1).
- Esperar a la segunda parte de una sesión doble (B2).
- Los nombres propios de actividades y el resto de cambios de esa rama.

## Cuándo se considera hecho

Día de carrera a pie: hay una carrera registrada. Otro día de entrenamiento: hay una actividad que no sea carrera. Descanso y libre no cambian. Basta la primera actividad válida.

## Criterios de aceptación

- [x] CA1 — Sin la actividad de hoy, la tarjeta muestra la sesión de hoy.
- [x] CA2 — Con lo de hoy hecho, muestra la sesión de mañana.
- [x] CA3 — Se listan todas las actividades de hoy en orden, cada una abre su ficha y queda el enlace al plan de hoy.
- [x] CA4 — En descanso o libre no cambia.
- [x] CA5 — La app nativa aplica la misma regla.
- [x] CA6 — Sin errores de consola ni scroll horizontal en móvil.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

La regla está en `ui/plan.js` (`sesionHecha`, `tarjetaHoy`, `hechasDelDia`, `textoHecha`), común a la web y a la exportación de la app nativa.

## Riesgos y datos sensibles

El cambio solo se ve cuando la actividad está sincronizada y el dashboard regenerado.

## Verificación

Veredictos y pruebas en `docs/criterios.md`.

## Registro de cambios de la spec

- 2026-11-28 — el usuario pidió traer el cambio a `main`; implementada y cerrada.
