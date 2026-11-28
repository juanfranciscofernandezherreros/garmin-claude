# Plan de tareas — 0049

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | Guardar la salida actual de la generación como referencia | CA2 | — | hecha |
| T2 | Separar el cálculo de los datos en `datos_dashboard.py` y comprobar que la generación da lo mismo | CA2, CA6 | — | hecha |
| T3 | Ruta `api/datos` con caché y protecciones en `notas_local.py` | CA1, CA4, CA5 | — | hecha |
| T4 | La página se sirve con los datos del momento y avisa si fallan | CA1, CA3, CA7 | — | hecha |
| T5 | Comprobaciones de la versión servida, lanzadores y skill | CA6, CA7 | — | hecha |
| T6 | README, ARQUITECTURA, ingeniería inversa y cierre | CA-cierre | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID`, o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
