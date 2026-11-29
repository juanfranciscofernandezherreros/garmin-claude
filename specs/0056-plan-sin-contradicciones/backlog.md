# Backlog — 0056

Ideas y pendientes que surgen durante este cambio pero **no entran en su alcance**. Cada ítem debe poder resolverse en una spec nueva.

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| B1 | Revisar los saltos de volumen: semana del 22/2 y, sobre todo, la del 8/3 tras la carrera | revisión del plan | alta | pendiente |
| B2 | Decidir si la fuerza del jueves 3/12 encaja con la semana de afinado | revisión del plan | media | pendiente |
| B3 | Que `comprobar.py plan` detecte por sí solo las frases que contradicen el calendario | revisión de la spec | media | pendiente |
| B4 | Comparar los entrenamientos guardados en Garmin con el plan | revisión del plan | baja | pendiente |
| B5 | La sesión del miércoles de la semana del 22/2 dice «el sábado, la larga más larga», pero la del 13/3 es 1 km más larga | implementación | baja | pendiente |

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

- **Fecha:** 2026-11-29
- **Resultado:** B1–B5 siguen `pendiente`. La spec no resolvía ítems de otras specs.

## Reglas

- Si algo aparece durante la implementación y es necesario para el objetivo, **no va aquí**: se añade a la spec y se pide aprobación.
