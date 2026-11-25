# Backlog — 0036

Ideas y pendientes que surgen durante este cambio pero **no entran en su alcance**. Cada ítem debe poder resolverse en una spec nueva.

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| B1 | Rellenar los «Commit: pendiente» del CHANGELOG con su hash | Revisión del SDD en el chat | media | pendiente |
| B2 | Que `comprobar.py specs` falle si una spec cerrada no tiene commit en el CHANGELOG | Revisión del SDD en el chat | media | pendiente |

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

- **Fecha:** 2026-11-25
- **Resultado:** B1 (hashes en el CHANGELOG) y B2 (comprobación de commit en el CHANGELOG) siguen `pendiente`. Esta spec no resolvía ítems de otras specs.

## Reglas

- Si algo aparece durante la implementación y es necesario para el objetivo, **no va aquí**: se añade a la spec y se pide aprobación.
