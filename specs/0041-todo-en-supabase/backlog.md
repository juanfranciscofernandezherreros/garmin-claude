# Backlog — 0041

Ideas y pendientes que surgen durante este cambio pero **no entran en su alcance**. Cada ítem debe poder resolverse en una spec nueva.

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| B1 | Borrar la carpeta data/ y el volumen de la base local, con confirmación del usuario | Alcance de la spec | media | pendiente |
| B2 | Desglosar en columnas lo que hoy se guarda en jsonb | Alcance de la spec | baja | pendiente |
| B3 | Copia de seguridad de la base de Supabase | Riesgos de la spec | media | pendiente |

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
- **Resultado:** B1, B2 y B3 siguen `pendiente`. Resuelto 0040/B1 (T4); 0040/B2 queda descartado porque ya no hay copia que hacer.

## Reglas

- Si algo aparece durante la implementación y es necesario para el objetivo, **no va aquí**: se añade a la spec y se pide aprobación.
