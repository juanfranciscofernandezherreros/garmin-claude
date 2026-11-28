# Backlog — 0042

Ideas y pendientes que surgen durante este cambio pero **no entran en su alcance**. Cada ítem debe poder resolverse en una spec nueva.

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| B1 | Seguimiento de hábitos con racha (por ejemplo, días seguidos sin Coca-Cola) | Petición del usuario sobre las notas | media | pendiente |
| B3 | Escribir y leer las notas desde el móvil y en la app nativa (incluye su tarjeta «Nueva nota») | Versión local de la spec | media | pendiente |
| B2 | Recordatorios con aviso en el móvil | Alcance (no incluye) | baja | pendiente |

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

- **Fecha:** 2026-11-28
- **Resultado:** B1, B2 y B3 siguen `pendiente`. No resolvía ítems de otras specs.

## Reglas

- Si algo aparece durante la implementación y es necesario para el objetivo, **no va aquí**: se añade a la spec y se pide aprobación.
