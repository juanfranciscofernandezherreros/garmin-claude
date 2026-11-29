# Backlog — 0055

Ideas y pendientes que surgen durante este cambio pero **no entran en su alcance**. Cada ítem debe poder resolverse en una spec nueva.

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| B1 | Historial y gráficas del estado de entrenamiento y de la carga | revisión de la spec | media | pendiente |
| B2 | Gráfica de evolución de la técnica de carrera | revisión de la spec | baja | pendiente |
| B3 | Mostrar la potencia, el efecto anaeróbico y el cambio de Body Battery de cada actividad, ya guardados | revisión de datos de Garmin | media | pendiente |
| B4 | Récords personales y zonas de pulso de Garmin | revisión de datos de Garmin | baja | pendiente |
| B5 | Siestas, hidratación y edad física | revisión de datos de Garmin | baja | pendiente |
| B6 | Aviso en Hoy cuando toque cambiar de zapatillas | revisión de la spec | baja | pendiente |
| B7 | Averiguar qué significa el número de la tendencia de forma, o quitarlo | implementación | media | pendiente |
| B8 | Verificar las traducciones de los códigos de estado que aún no se han visto en respuestas reales | implementación | baja | pendiente |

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
- **Resultado:** B1–B8 siguen `pendiente`. La spec no resolvía ítems de otras specs.

## Reglas

- Si algo aparece durante la implementación y es necesario para el objetivo, **no va aquí**: se añade a la spec y se pide aprobación.
