# Plan de tareas — 0051

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | Actualizar las actividades cambiadas de los últimos 30 días y su detalle, con pruebas simuladas | CA1, CA2 | — | hecha |
| T2 | Avisar de las borradas en Garmin y añadir `--borrar-eliminadas` con sus protecciones | CA3, CA4 | — | hecha |
| T3 | Repasar 7 días y rellenar los huecos diarios de los últimos 90 | CA5 | — | hecha |
| T4 | Reintentar los apartados que faltan en el detalle | CA6 | — | hecha |
| T5 | Recuentos en la salida y en `sync.log`; ejecución real | CA7, CA8 | — | hecha |
| T6 | Skill, README, ARQUITECTURA, CHANGELOG, ingeniería inversa y revisión del backlog | CA-cierre | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID` (por ejemplo `0002/B2`), o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
