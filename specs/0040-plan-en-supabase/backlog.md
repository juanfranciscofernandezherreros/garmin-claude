# Backlog — 0040

Ideas y pendientes que surgen durante este cambio pero **no entran en su alcance**. Cada ítem debe poder resolverse en una spec nueva.

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| B1 | Que build_dashboard.py lea de Supabase también los datos de Garmin, en lugar de data/ | Alcance de la spec | media | hecho (spec 0041, T4) |
| B2 | Pasar la copia a Supabase (paso 1b de actualizar-dashboard) a un script, para que también la hagan los lanzadores | Revisión de la skill | media | descartado |
| B3 | Cerrar la spec 0037 como sustituida y recoger lo que quede de ella | Registro de la spec | baja | pendiente |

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
- **Resultado:** B1, B2 y B3 siguen `pendiente`. Resuelto 0031/B2 (T3).

## Reglas

- Si algo aparece durante la implementación y es necesario para el objetivo, **no va aquí**: se añade a la spec y se pide aprobación.

- 2026-11-28: B2 descartado por la spec 0041: la sincronización guarda directamente en Supabase, así que no hay copia que hacer desde los lanzadores.
