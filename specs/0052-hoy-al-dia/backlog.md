# Backlog — 0052

Ideas y pendientes que surgen durante este cambio pero **no entran en su alcance**. Cada ítem debe poder resolverse en una spec nueva.

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| B1 | Hoy: mostrar los carbohidratos del día junto a las calorías, con enlace a Nutrición | propuesta en la conversación | baja | hecho (spec 0053, T2) |
| B2 | Hoy: nota rápida sobre cómo ha ido la sesión, con las notas existentes | propuesta en la conversación | baja | pendiente |
| B3 | Hoy: una línea con la sesión de mañana | propuesta en la conversación | baja | pendiente |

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
- **Resultado:** B1–B3 siguen `pendiente`; ninguno entraba en el alcance. La spec no resolvía ítems de otras specs.

## Reglas

- Si algo aparece durante la implementación y es necesario para el objetivo, **no va aquí**: se añade a la spec y se pide aprobación.
