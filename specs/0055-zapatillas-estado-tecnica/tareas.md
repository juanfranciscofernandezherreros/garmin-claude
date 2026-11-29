# Plan de tareas — 0055

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | Pedir y guardar zapatillas y estado de entrenamiento, con pruebas simuladas | CA1, CA2 | — | hecha |
| T2 | Tarjeta de zapatillas | CA3 | — | hecha |
| T3 | Tarjetas de estado de entrenamiento y equilibrio de carga, en español y con fecha | CA4, CA5 | — | hecha |
| T4 | Técnica de carrera en la ficha de actividad | CA6 | — | hecha |
| T5 | App nativa, `datos.json` y `paridad.json` | CA8 | — | hecha |
| T6 | Sincronización real, navegador y comprobaciones | CA1, CA7, CA8 | — | hecha |
| T7 | ARQUITECTURA, README, CHANGELOG, ingeniería inversa y revisión del backlog | CA-cierre | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID` (por ejemplo `0002/B2`), o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
