# Plan de tareas — 0058

Desglose de la spec en tareas pequeñas y comprobables, en orden de ejecución.

| # | Tarea | Criterios | Backlog | Estado |
|---|---|---|---|---|
| T1 | `notas_local.py`: `sincronizar()` con cerrojo, límite de tiempo, órdenes fijas y resumen de recuentos; ruta `POST api/sincronizar` en `RUTAS` y en `docs/openapi.json` | CA2, CA3, CA4, CA5 | 0049/B1 | hecha |
| T2 | `build_dashboard.py`: botón «Sincronizar con Garmin» en `#recarga`, estados «Sincronizando…», resumen o error y nueva lectura | CA1, CA6 | 0049/B1 | hecha |
| T3 | `comprobar.py` y `comprobar_navegador.js`: protecciones de la ruta y botón solo en la versión servida, sin llamar a Garmin | CA2, CA5, CA6, CA7 | — | hecha |
| T4 | Prueba real en `http://127.0.0.1:5182`: sincronización, doble pulsación y sin tokens; escritorio, 375 px y tema oscuro | CA1, CA3, CA4, CA7 | — | hecha |
| T5 | Documentación: `privacidad.md`, skill `dashboard-al-dia`, README, ARQUITECTURA, CHANGELOG, `docs/criterios.md`, `docs/fuente/` y `python docs/generar.py` | CA8 | — | hecha |
| T6 | Cierre: backlog de esta spec revisado y 0049/B1 marcado `hecho` | CA-cierre | — | hecha |

- **Backlog:** el ítem de backlog que resuelve la tarea, como `spec/ID` (por ejemplo `0002/B2`), o `—` si no resuelve ninguno.
- **Estados:** `pendiente`, `en curso`, `hecha`, `bloqueada` (con motivo).

## Reglas

- Cada tarea cubre al menos un criterio de aceptación de la spec.
- Una tarea no se marca `hecha` sin verificación.
- **Si la tarea resuelve un ítem de backlog**, al pasar a `en curso` el ítem pasa a `en curso (spec NNNN, Tn)`, y al pasar a `hecha` el ítem pasa a `hecho (spec NNNN, Tn)`. Se actualiza en el backlog de la spec de origen.
- Si una tarea no se puede hacer como está escrita, se para, se anota el motivo y se vuelve a la spec.
