# Plan de tareas — 0050

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | Escribir `docs/openapi.json` y validarlo | CA1 | — | hecha |
| T2 | Traer Swagger UI a `ui/vendor/swagger-ui/` con versión y huella anotadas | CA2 | — | hecha |
| T3 | Rutas `api/openapi.json` y `api/docs` en `notas_local.py`, con sus protecciones | CA2, CA3, CA4, CA6 | — | hecha |
| T4 | Comprobación de rutas en `comprobar.py docs` | CA5 | — | hecha |
| T5 | Regla de privacidad, README, ARQUITECTURA, ingeniería inversa y cierre | CA-cierre | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID`, o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
