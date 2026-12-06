# Backlog — 0076

Ideas y pendientes que surgen durante este cambio pero **no entran en su alcance**. Cada ítem debe poder resolverse en una spec nueva.

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| B1 | Arreglos del análisis de la spec 0075 (prueba de CA3, esperas fijas en la prueba del corte y textos): candidata a primera spec con Spec Kit | `/speckit-analyze` (2026-12-06) | media | descartado (2026-12-06): no es urgente; el usuario decide no seguir con él |
| B2 | Valorar la extensión `git` de Spec Kit (una rama por spec) frente a la regla `pasar-a-main.md` | Diseño de la spec 0076 | baja | hecho (spec 0080, T010) |
| B3 | La auditoría de `docs/generar.py` marca «arquitectura» en rojo en las specs 0006, 0044, 0047 y 0072: `ARQUITECTURA.md` no las cita. Ya pasaba antes de esta spec | Verificación de la spec 0076 | baja | descartado (2026-12-06): no es urgente; el usuario decide no seguir con él |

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

2026-12-06: B1, B2 y B3 siguen `pendiente` (fuera del alcance; B1 es buena candidata a primera spec con Spec Kit). No resuelve ítems de otras specs.

## Reglas

- Si algo aparece durante la implementación y es necesario para el objetivo, **no va aquí**: se añade a la spec y se pide aprobación.

- **Actualización 2026-12-06:** B1, B2 y B3 → `descartado` por decisión del usuario (no son urgentes). No quedan ítems pendientes en esta spec.
- **Actualización 2026-12-06 (spec 0080):** B2 → `hecho (spec 0080, T010)`: la extensión `git` de Spec Kit se instala dentro de la política de Git automática.
