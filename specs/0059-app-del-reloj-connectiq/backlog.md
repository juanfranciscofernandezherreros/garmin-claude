# Backlog — 0059

Ideas y pendientes que surgen durante este cambio pero **no entran en su alcance**. Cada ítem debe poder resolverse en una spec nueva.

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| B1 | Datos al día en el reloj sin recompilar: pedirlos a través del móvil a un servicio HTTPS con autenticación (exigiría abrir algo a la red, hoy prohibido por la regla de privacidad). | Alcance de la spec | baja | pendiente |
| B2 | Campo de datos para la actividad de carrera: ritmo o km objetivo de la sesión de hoy frente al real. | Preguntas de la spec | media | pendiente |
| B3 | Esfera de reloj con la hora y la sesión del día o los km de la semana. | Preguntas de la spec | baja | pendiente |
| B4 | Más relojes (255S, 955, Fēnix…): productos en `manifest.xml` y prueba de cada pantalla. | Preguntas de la spec | baja | pendiente |
| B5 | Sesión del plan como entrenamiento nativo de Garmin (guía serie a serie al correr): crearlo en Garmin Connect con `scripts/entrenamientos/` y programarlo en el calendario para que se sincronice al reloj. Escribe en Garmin Connect: necesita confirmación expresa del usuario en cada envío. | Respuesta del usuario | alta | pendiente |
| B6 | Más datos en el reloj: actividades recientes, récords, zapatillas y nutrición, si caben en memoria. | Respuesta del usuario | baja | pendiente |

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

- **Fecha:** AAAA-MM-DD
- **Resultado:** estado de cada ítem comprobado. Si no hubo ítems, «Sin pendientes».

## Reglas

- Si algo aparece durante la implementación y es necesario para el objetivo, **no va aquí**: se añade a la spec y se pide aprobación.
