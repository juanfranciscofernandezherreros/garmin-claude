# Backlog — 0075

Ideas y pendientes que surgen durante este cambio pero **no entran en su alcance**. Cada ítem debe poder resolverse en una spec nueva.

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| B1 | La página del dashboard pesa unos 4 MB y se genera en cada petición; valorar comprimirla o aligerarla para que tarde menos y haya menos cortes | Análisis de la traza (2026-12-06) | baja | descartado (2026-12-06): no es urgente; el usuario decide no seguir con él |

## Estados

| Estado | Cuándo |
|---|---|
| `pendiente` | Nadie lo está resolviendo. |
| `en curso (spec NNNN, Tn)` | La tarea `Tn` de la spec `NNNN`, que lo resuelve, está en curso. |
| `hecho (spec NNNN, Tn)` | Esa tarea está `hecha` y verificada. |
| `descartado` | No se hará. Indica el motivo. |

**Regla:** el estado se actualiza aquí, en el backlog de **esta** spec, en el mismo momento en que cambia la tarea que lo resuelve, aunque esa tarea sea de otra spec.

## Revisión al cierre

Obligatoria antes de cerrar la spec.

2026-12-06: B1 sigue `pendiente` (aligerar la página es otra spec). No resuelve ítems de otras specs.

## Reglas

- Si algo aparece durante la implementación y es necesario para el objetivo, **no va aquí**: se añade a la spec y se pide aprobación.

- **Actualización 2026-12-06:** B1 → `descartado` por decisión del usuario (no es urgente). No quedan ítems pendientes en esta spec.
