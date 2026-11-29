# Backlog — 0053

Ideas y pendientes que surgen durante este cambio pero **no entran en su alcance**. Cada ítem debe poder resolverse en una spec nueva.

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| B1 | Varios menús por tipo de día para no repetir siempre el mismo | revisión de la spec | baja | pendiente |
| B2 | Calcular las cantidades de los menús para que cuadren con las calorías y los carbohidratos de cada tipo de día | revisión de la spec | media | pendiente |
| B3 | Aplicar la subida de carbohidratos de los dos días antes de una carrera | revisión de la spec | baja | pendiente |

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
- **Resultado:** B1–B3 siguen `pendiente`. 0052/B1 queda `hecho` en su backlog de origen.

## Reglas

- Si algo aparece durante la implementación y es necesario para el objetivo, **no va aquí**: se añade a la spec y se pide aprobación.
