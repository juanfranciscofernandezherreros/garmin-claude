# Plan de tareas — 0076

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | `specify init` en una carpeta temporal y copia de `.specify/` al proyecto, sin skills | CA1 | — | hecha |
| T2 | Numeración de 4 cifras en `create-new-feature.ps1` | CA2, CA5 | — | hecha |
| T3 | Plantillas en español en `.specify/templates/overrides/` (spec, plan, tasks y checklist) | CA2, CA3 | — | hecha |
| T4 | Constitución en español (`.specify/memory/constitution.md`) | CA4 | — | hecha |
| T5 | `comprobar.py specs` con los dos formatos y sus casos de error | CA5 | — | hecha |
| T6 | `docs/generar.py` con los dos formatos | CA6 | — | hecha |
| T7 | `sdd.md`, `specs/README.md`, nota en `specs/_plantilla/`, `CLAUDE.md`, `ARQUITECTURA.md` y `docs/fuente/` | CA7 | — | hecha |
| T8 | Prueba de `/speckit-specify` en una copia temporal | CA2 | — | hecha |
| T9 | CHANGELOG, `docs/criterios.md`, `historial.json`, `python docs/generar.py`, comprobaciones y generación | CA6, CA7, CA8 | — | hecha |
| T10 | Revisión del backlog al cierre | CA-cierre | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID` (por ejemplo `0002/B2`), o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
