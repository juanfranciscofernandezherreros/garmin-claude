# 0004 — Backlog por spec, con estado que sigue a las tareas (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-24
- **Tipo:** documentación (proceso)
- **Sustituye a:** spec 0003 (backlog global)
- **Afecta a:** `BACKLOG.md` (se elimina), backlogs de 0001, 0002 y 0003, `specs/_plantilla/backlog.md`, `specs/_plantilla/spec.md`, `specs/README.md`, `.claude/rules/sdd.md`, `.claude/skills/cambio-sdd/SKILL.md`, `ARQUITECTURA.md`, `CHANGELOG.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

El usuario no quiere un backlog global. Quiere que cada spec mantenga su propio backlog, como antes, y que el estado de cada ítem cambie cuando se hacen las tareas que lo resuelven. Con la 0003, los ítems pasaron a «pasa al backlog global» y dejaron de reflejar si estaban hechos o no.

## Objetivo

Cada ítem del backlog de una spec muestra en todo momento si está pendiente, en curso, hecho o descartado, y dónde se resolvió. No hay backlog global.

## Alcance

**Incluye:**
- Eliminar `BACKLOG.md`.
- En los backlogs de 0001, 0002 y 0003, devolver cada ítem a su estado real: hoy todos `pendiente` (ninguno se ha resuelto).
- Estados del backlog: `pendiente`, `en curso (spec NNNN, Tn)`, `hecho (spec NNNN, Tn)`, `descartado` (con motivo).
- **Regla nueva:** cuando una tarea que resuelve un ítem de backlog pasa a `hecha`, el ítem pasa a `hecho` **en ese mismo momento**, en el backlog de la spec de origen. Si la tarea empieza, el ítem pasa a `en curso`.
- En `tareas.md`, una columna «Backlog» para indicar qué ítem resuelve cada tarea (por ejemplo `0002/B2`).
- Al cerrar una spec, se revisa su backlog para comprobar que los estados son correctos. Se mantiene la «Revisión al cierre», sin referencias a un backlog global.
- Actualizar plantillas, `specs/README.md`, la regla `sdd.md`, el skill `cambio-sdd` y `ARQUITECTURA.md`.
- Marcar la spec 0003 como `sustituida por 0004`. No se borra.

**No incluye:**
- Resolver ningún ítem del backlog.

## Criterios de aceptación

- [x] CA1 — `BACKLOG.md` no existe y nada lo referencia (salvo el registro histórico de 0003 y el changelog).
- [x] CA2 — Los backlogs de 0001, 0002 y 0003 muestran el estado real de cada ítem (`pendiente`) y su «Revisión al cierre» no menciona un backlog global.
- [x] CA3 — La plantilla de `tareas.md` tiene la columna «Backlog».
- [x] CA4 — La plantilla de `backlog.md` lista los estados nuevos y la regla de actualizarlos al terminar la tarea.
- [x] CA5 — `specs/README.md`, `.claude/rules/sdd.md` y el skill `cambio-sdd` dicen que el estado del ítem se actualiza cuando su tarea pasa a `hecha`.
- [x] CA6 — La spec 0003 está marcada como `sustituida por 0004`.
- [x] CA-cierre — Backlog de esta spec revisado con el proceso nuevo.

## Diseño

- El backlog sigue en `specs/NNNN/backlog.md`. Cada ítem conserva su ID local (`B1`, `B2`…). Para citarlo desde otra spec: `0002/B2`.
- Una spec que resuelve un ítem de otra lo indica en su `tareas.md` (columna «Backlog») y actualiza el backlog de la spec de origen.

## Riesgos y datos sensibles

- Olvidar actualizar el backlog de la spec de origen. Se mitiga con la columna «Backlog» de `tareas.md` y con la revisión al cierre.

## Verificación

- CA1: buscar «BACKLOG.md» en el proyecto.
- CA2–CA6: lectura de los ficheros.

## Registro de cambios de la spec

- 2026-11-24 — creada (borrador).
- 2026-11-24 — aprobada por el usuario e implementada.
- 2026-11-24 — cerrada. CA1–CA6 y CA-cierre verificados. Las cuatro mejoras propuestas, que solo estaban en el backlog global, se pasaron al backlog de 0003 (B2–B5) para no perderlas.
