# Plan de tareas — 0075

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | `CORTADA` y `try` en `Manejador._responder` | CA1, CA3 | — | hecha |
| T2 | `Servidor.handle_error` que calla solo los cortes | CA1, CA2 | — | hecha |
| T3 | Caso «cliente que corta» en `comprobar.py servidor` y generación en OK | CA4 | — | hecha |
| T4 | `ARQUITECTURA.md`, `CHANGELOG.md`, `docs/criterios.md`, `docs/fuente/historial.json` y `python docs/generar.py` | CA5 | — | hecha |
| T5 | Revisión del backlog al cierre | CA-cierre | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID` (por ejemplo `0002/B2`), o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
