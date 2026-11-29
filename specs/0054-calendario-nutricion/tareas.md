# Plan de tareas — 0054

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | `ui/nutricion.js`: comida de cualquier fecha y semanas de cada mes, con pruebas en Node | CA1, CA2, CA3, CA5 | — | hecha |
| T2 | Calendario y detalle del día en la pestaña Nutrición, en lugar de «Hoy» y «Esta semana» | CA1, CA2, CA3, CA4, CA6 | — | hecha |
| T3 | App nativa, `datos.json` y `paridad.json` | CA8 | — | hecha |
| T4 | Verificación en el navegador y comprobaciones | CA6, CA7, CA8 | — | hecha |
| T5 | ARQUITECTURA, README si cambia el uso, CHANGELOG, ingeniería inversa y revisión del backlog | CA-cierre | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID` (por ejemplo `0002/B2`), o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
