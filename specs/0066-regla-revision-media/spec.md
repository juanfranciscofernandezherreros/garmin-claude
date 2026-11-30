# 0066 — Regla de revisión de la media (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-30
- **Tipo:** documentación y configuración
- **Afecta a:** `.claude/rules/revision-media.md`, `CLAUDE.md`, documentación
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Hay que revisar varias veces, de aquí a marzo, si el objetivo de la media sigue siendo adecuado, y hacerlo siempre con los mismos datos y criterios.

## Objetivo

Que el usuario diga «haz la revisión de la media» y reciba siempre el mismo tipo de informe, con una recomendación sobre el objetivo.

## Alcance

**Incluye** una regla, siempre activa, que fija:
- **Cuándo:** al pedirlo el usuario. Fechas previstas: finales de enero, el 14/02, el 27/02, el 13/03 (la principal, con la recuperación de los días siguientes) y el 20/03. Si en una conversación ya ha pasado una de esas fechas sin revisión, se recuerda una sola vez.
- **Datos:** pedir la revisión incluye sincronizar con Garmin, sin borrar nada. Después se leen las actividades (con sus parciales), la recuperación, las Notas y el plan desde la última revisión.
- **Antes de concluir:** preguntar en un solo mensaje lo que los datos no dicen: sensaciones, si podía haber seguido, dolor o cargazón y rozaduras.
- **Señales:** sesiones y kilómetros hechos frente a lo previsto, tiradas largas, ritmo de los finales a ritmo de media, recuperación, y dolor o molestias. Cada una como «bien», «dudosa», «mal» o «sin datos».
- **Resultado:** una tabla breve y una recomendación: mantener el objetivo, volver al de reserva o esperar a la siguiente revisión. Una sola sesión no decide.
- **Límites:** la regla no cambia el plan ni el objetivo; se proponen y los aprueba el usuario. No escribe nada en Garmin. Ante dolor que persiste, empeora o cambia la forma de correr, se recomienda parar y consultar a un profesional.

**No incluye:**
- Avisos automáticos, tareas programadas ni avisos al móvil: la regla solo actúa en una conversación.
- Cambios en el dashboard, en el calendario o artículos nuevos.

## Criterios de aceptación

- [x] CA1 — La regla `revision-media.md` recoge cuándo, datos, preguntas, señales, resultado y límites.
- [x] CA2 — El objetivo vigente y el ritmo se leen del plan; la regla no los copia.
- [x] CA3 — La regla está en `CLAUDE.md`, `ARQUITECTURA.md` y `docs/fuente/reglas.json`; `comprobar.py reglas`, `specs` y `docs` en OK.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- Un fichero de regla, como `peso.md` (spec 0061). Sin código nuevo.
- El objetivo de reserva es el anterior al vigente; la regla dice de dónde sacarlo (preguntar si no está claro).
- Descartado: una tarea programada (en este proyecto nada programado depende de Claude).

## Riesgos y datos sensibles

- Los datos de la revisión son de salud: se enseñan en el chat y no se copian a git, specs ni registros.

## Verificación

- Lectura de la regla contra el alcance y comprobaciones. La primera revisión real se hará cuando toque.

## Registro de cambios de la spec

- 2026-11-30 — creada.
- 2026-11-30 — aprobada por el usuario, escrita y comprobada.
