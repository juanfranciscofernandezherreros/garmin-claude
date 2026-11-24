# 0003 — El backlog se actualiza al cerrar cada spec (SDD)

- **Estado:** sustituida por 0004
- **Fecha:** 2026-11-24
- **Tipo:** documentación (proceso)
- **Afecta a:** `specs/README.md`, `specs/_plantilla/backlog.md`, `specs/_plantilla/spec.md`, `.claude/rules/sdd.md`, `.claude/skills/cambio-sdd/SKILL.md`, `BACKLOG.md` (nuevo), backlogs de 0001 y 0002
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Al cerrar las specs 0001 y 0002 su backlog no se revisó: los ítems siguen en `pendiente` sin fecha ni decisión. El proceso dice que se clasifica al cerrar, pero ningún paso obliga a hacerlo ni deja constancia. Y como cada backlog vive dentro de su spec, los pendientes de specs cerradas dejan de verse.

## Objetivo

Ninguna spec se cierra sin revisar su backlog, y todos los pendientes abiertos del proyecto se ven en un único sitio.

## Alcance

**Incluye:**
- **Backlog global** `BACKLOG.md` en la raíz: todos los ítems abiertos de todas las specs, con su origen, prioridad y estado.
- **Cierre obligatorio del backlog de cada spec:** sección «Revisión al cierre» con fecha y la decisión de cada ítem (`pasa al backlog global`, `pasa a spec NNNN`, `descartado` con motivo, `hecho`).
- La spec no puede pasar a `cerrada` sin esa sección rellena. Se añade como criterio fijo en la plantilla de `spec.md`.
- Actualizar el proceso en `specs/README.md`, la regla `sdd.md` y el skill `cambio-sdd`.
- **Aplicarlo ya** a los backlogs de 0001 y 0002 y llevar sus pendientes al backlog global.
- Añadir al backlog global las cuatro propuestas de mejora del 24/11 (plan en JSON, comprobación automática al generar, diseño, objetos en lugar de listas por posición).

**No incluye:**
- Resolver ningún ítem del backlog.
- Cambiar el formato de `spec.md` o `tareas.md` más allá del criterio de cierre.

## Criterios de aceptación

- [x] CA1 — Existe `BACKLOG.md` con todos los ítems abiertos de 0001 y 0002 y las cuatro propuestas, cada uno con ID global, origen, prioridad y estado.
- [x] CA2 — Los backlogs de 0001 y 0002 tienen su «Revisión al cierre» con fecha y la decisión de cada ítem.
- [x] CA3 — La plantilla de `backlog.md` incluye la sección «Revisión al cierre».
- [x] CA4 — La plantilla de `spec.md` incluye un criterio fijo: «Backlog revisado y sincronizado con `BACKLOG.md`».
- [x] CA5 — `specs/README.md`, `.claude/rules/sdd.md` y el skill `cambio-sdd` dicen que no se cierra una spec sin revisar su backlog y actualizar `BACKLOG.md`.
- [x] CA6 — Al cerrar esta misma spec, su backlog se revisa con el proceso nuevo.

## Diseño

- **IDs globales:** `BL-001`, `BL-002`… en `BACKLOG.md`. Cada ítem guarda su ID de origen (por ejemplo `0001/B3`) para no perder la trazabilidad.
- **Estados globales:** `pendiente`, `en spec NNNN`, `hecho` (con spec), `descartado` (con motivo).
- **Flujo al cerrar una spec:**
  1. Revisar cada ítem del `backlog.md` de la spec.
  2. Los que siguen abiertos pasan a `BACKLOG.md` con un ID global.
  3. Rellenar «Revisión al cierre» con fecha y la decisión de cada ítem.
  4. Solo entonces `spec.md` pasa a `cerrada`.
- **Flujo al abrir una spec que resuelve un ítem:** el ítem pasa a `en spec NNNN` en `BACKLOG.md`. Al cerrar esa spec, pasa a `hecho`.

## Riesgos y datos sensibles

- Duplicar ítems entre el backlog de la spec y el global. Se evita con el ID de origen.
- Sin datos personales en el backlog.

## Verificación

- CA1, CA2: lectura de `BACKLOG.md` y de los dos backlogs.
- CA3, CA4: lectura de las plantillas.
- CA5: búsqueda de «BACKLOG.md» y «Revisión al cierre» en los tres ficheros del proceso.
- CA6: el backlog de 0003 tiene su revisión antes de cerrar la spec.

## Registro de cambios de la spec

- 2026-11-24 — creada (borrador).
- 2026-11-24 — aprobada por el usuario e implementada.
- 2026-11-24 — cerrada. CA1–CA6 verificados. Su backlog se revisó con el proceso nuevo (B1 → BL-010).
- 2026-11-24 — sustituida por la spec 0004: el usuario no quiere backlog global. `BACKLOG.md` eliminado; cada spec mantiene su backlog con estado que sigue a las tareas.
