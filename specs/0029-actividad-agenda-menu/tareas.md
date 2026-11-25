# Plan de tareas — 0029

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | Actividad: lista de 20 en 20 con «Ver 20 más» y reinicio al filtrar | CA1, CA2, CA3 | — | hecha |
| T2 | Agenda: semanas antiguas plegadas con `<details>` | CA4, CA5 | — | hecha |
| T3 | Menú ☰ abierto con fondo opaco | CA6 | — | hecha |
| T4 | Verificación en 1280 y 375 px, tema oscuro, fichas y `comprobar.py navegador` | CA1–CA7 | — | hecha |
| T5 | Registro: ARQUITECTURA, `docs/fuente/`, CHANGELOG, criterios, historial, `docs/generar.py` y `comprobar.py` | CA-cierre | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID` (por ejemplo `0002/B2`), o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
