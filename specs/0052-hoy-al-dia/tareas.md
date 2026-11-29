# Plan de tareas — 0052

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | `ui/salud.js`: qué es de hoy y recomendación sin datos, con pruebas en Node | CA1, CA2, CA3 | — | hecha |
| T2 | Textos de las tarjetas de Hoy con la fecha correcta | CA1, CA2 | — | hecha |
| T3 | Leer la última sincronización y mostrarla con su aviso | CA4 | — | hecha |
| T4 | Tarjeta «Qué hacer» | CA5 | — | hecha |
| T5 | App nativa, `datos.json` y `paridad.json` | CA7 | — | hecha |
| T6 | Verificación en el navegador y comprobaciones | CA6, CA7 | — | hecha |
| T7 | ARQUITECTURA, README si cambia el uso, CHANGELOG, ingeniería inversa y revisión del backlog | CA-cierre | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID` (por ejemplo `0002/B2`), o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
