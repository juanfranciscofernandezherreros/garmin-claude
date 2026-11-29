# Plan de tareas — 0056

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | Frases que miran el calendario y huecos nuevos, probadas con una copia del plan | CA4, CA5 | — | pendiente |
| T2 | Textos fijos del código: fases y Nutrición | CA3 | — | pendiente |
| T3 | Resumen del entrenador, con pruebas de fechas | CA6 | — | pendiente |
| T4 | Preparar los cambios del plan y probarlos sin escribir | CA1, CA2, CA3, CA7 | — | pendiente |
| T5 | Pasar el código a la versión principal y, a la vez, escribir el plan con `plan_bd.py` | CA7, CA8 | — | pendiente |
| T6 | ARQUITECTURA, CHANGELOG, ingeniería inversa y revisión del backlog | CA-cierre | — | pendiente |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID` (por ejemplo `0002/B2`), o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
