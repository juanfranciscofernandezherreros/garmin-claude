# Backlog — 0032

Ideas y pendientes que surgen durante este cambio pero **no entran en su alcance**. Cada ítem debe poder resolverse en una spec nueva.

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| B1 | Borrar la carpeta antigua `C:\Develop\garmin-apk` cuando la nueva APK esté probada (lo haces tú o lo pides) | Alcance de la spec | baja | pendiente |
| B2 | APK *release* firmada con clave propia | Alcance de la spec | baja | pendiente |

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
- **Resultado:** B1 (borrar `C:\Develop\garmin-apk`) y B2 (APK firmada) siguen `pendiente`. Resolvió 0026/B1, marcado `hecho (spec 0032, T3)` en su backlog.

## Reglas

- Si algo aparece durante la implementación y es necesario para el objetivo, **no va aquí**: se añade a la spec y se pide aprobación.
