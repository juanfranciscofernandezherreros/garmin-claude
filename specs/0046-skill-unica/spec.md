# 0046 — Un solo skill para dejar el dashboard al día (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-28
- **Tipo:** documentación
- **Afecta a:** `.claude/skills/`, `.claude/rules/`, `CLAUDE.md`, README, ARQUITECTURA e ingeniería inversa
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Había nueve skills y el usuario quiere uno que haga todo el proceso de poner el dashboard al día.

## Objetivo

Un único skill, `dashboard-al-dia`, y ninguno más.

## Alcance

**Incluye:** crear el skill, borrar los demás, quitar sus referencias y conservar en las reglas lo imprescindible para cambiar el plan.

**No incluye:** compilar las apps; cambiar los lanzadores.

## Criterios de aceptación

- [x] CA1 — Solo queda un skill en el proyecto.
- [x] CA2 — El skill deja el dashboard al día y abierto, sin compilar apps.
- [x] CA3 — No quedan referencias a las skills borradas en reglas ni documentación viva.
- [x] CA4 — Las comprobaciones pasan.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

El skill sigue los mismos pasos que se venían haciendo a mano.

## Riesgos y datos sensibles

Se pierden las guías detalladas de las skills borradas (revisión semanal, arreglo de la sincronización, ajuste del Resumen, creación de entrenamientos, verificación y proceso SDD paso a paso). Se pueden recuperar del historial de git.

## Verificación

Veredictos en `docs/criterios.md`.

## Registro de cambios de la spec

- 2026-11-28 — pedida por el usuario; implementada y cerrada.
