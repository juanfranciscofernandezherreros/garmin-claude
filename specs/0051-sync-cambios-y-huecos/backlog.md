# Backlog — 0051

Ideas y pendientes que surgen durante este cambio pero **no entran en su alcance**. Cada ítem debe poder resolverse en una spec nueva.

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| B1 | El skill `dashboard-al-dia` no debe ejecutar `build_dashboard.py` para ver el dashboard; solo cuando se pida la copia sin conexión, las apps o las comprobaciones | conversación con el usuario | media | pendiente |
| B2 | Nutrición: el objetivo, varias fechas, las calorías por tipo de día, los menús y las reglas están fijos en `ui/nutricion.js` | revisión previa a la spec | baja | pendiente |
| B3 | Se descargan tipos de datos diarios que el dashboard no usa: decidir si se muestran o se dejan de pedir | revisión previa a la spec | baja | pendiente |
| B4 | VO2 max y predicciones se sustituyen enteros con el último año: lo anterior se perdería | revisión previa a la spec | media | pendiente |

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
- **Resultado:** B1–B4 siguen `pendiente`; ninguno entraba en el alcance. La spec no resolvía ítems de otras specs.

## Reglas

- Si algo aparece durante la implementación y es necesario para el objetivo, **no va aquí**: se añade a la spec y se pide aprobación.
