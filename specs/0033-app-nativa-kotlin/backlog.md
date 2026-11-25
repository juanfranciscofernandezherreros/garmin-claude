# Backlog — 0033

Ideas y pendientes que surgen durante este cambio pero **no entran en su alcance**. Cada ítem debe poder resolverse en una spec nueva.

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| B1 | Pantalla Resumen completa (avisos, consejos, KPI y volumen de 12 semanas) | Fase 2 | media | hecho (spec 0034, T3) |
| B2 | Franja «Cómo estás» en Hoy: sacar `recovery()` a un fichero común y exportarla | Fase 2 | media | hecho (spec 0034, T2) |
| B3 | Pantalla Forma con gráficas nativas (umbral, VO2 máx., sueño, VFC) | Fase 3 | baja | hecho (spec 0034, T4) |
| B4 | Pantalla Actividad: lista y detalle de cada actividad | Fase 3 | baja | hecho (spec 0034, T5) |
| B5 | Pantalla Nutrición | Fase 3 | baja | hecho (spec 0034, T7) |
| B6 | Widget de pantalla de inicio con la sesión de hoy | Idea | baja | pendiente |
| B7 | Decidir si se retira la app de Cordova (`apk/`) | Alcance de la spec | baja | pendiente |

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
- **Resultado:** B1 a B7 siguen `pendiente` (fases siguientes de la app nativa). Esta spec no resolvía ítems de otras specs.

## Reglas

- Si algo aparece durante la implementación y es necesario para el objetivo, **no va aquí**: se añade a la spec y se pide aprobación.
