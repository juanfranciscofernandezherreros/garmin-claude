# Plan de tareas — 0034

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | `android/paridad.json` y comprobación de igualdad en `comprobar.py android` | CA1 | — | hecha |
| T2 | Hoy: `ui/salud.js` (recuperación y pasos), exportación y tarjetas nativas | CA2, CA9 | 0033/B2 | hecha |
| T3 | Resumen completo | CA3 | 0033/B1 | hecha |
| T4 | Forma con gráficas nativas | CA4 | 0033/B3 | hecha |
| T5 | Actividad: lista, filtro y detalle | CA5 | 0033/B4 | hecha |
| T6 | Agenda y Plan: tarjetas que faltan | CA6 | — | hecha |
| T7 | Nutrición | CA7 | 0033/B5 | hecha |
| T8 | Siete secciones en la navegación, sin pendientes; regla, documentación y cierre | CA8, CA9, CA-cierre | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID` (por ejemplo `0002/B2`), o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
