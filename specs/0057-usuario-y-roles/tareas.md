# Plan de tareas — 0057

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | Escribir la migración y la de deshacer, y ensayarla en Supabase sin guardar | CA1, CA2, CA3, CA4, CA7 | — | pendiente |
| T2 | Usuario activo y filtro por usuario en `plan_bd.py`, `datos_bd.py` y `notas_local.py`, probados con un segundo usuario que se deshace | CA5 | — | hecha |
| T3 | Pasar el código a la versión principal y, a la vez, aplicar la migración | CA1, CA2, CA3, CA4, CA7 | — | en curso |
| T4 | Comprobar sincronización, plan, pesajes, notas y dashboard | CA6 | — | pendiente |
| T5 | Esquema base, ARQUITECTURA, README, regla de privacidad, CHANGELOG, ingeniería inversa y revisión del backlog | CA-cierre | — | pendiente |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID` (por ejemplo `0002/B2`), o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
