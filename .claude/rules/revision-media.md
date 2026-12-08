# Revisión de la media

Se aplica siempre (spec 0066). Cuando el usuario diga **«haz la revisión de la media»** (o algo equivalente), se hace **siempre igual**.

## Cuándo

- Se hace al pedirlo. No hay nada programado ni avisos al móvil.
- Fechas previstas: finales de enero, 14/02, 27/02, **13/03 (la principal, mirando también la recuperación de los días siguientes)** y 20/03 (confirmación).
- Si en una conversación ya ha pasado una de esas fechas y no consta la revisión, recuérdalo **una sola vez**.
- Si el plan cambia de fechas, manda el calendario del plan: di qué fecha ha cambiado.

## 1. Datos

1. Pedir la revisión incluye sincronizar: `backend\app\cli\garmin_sync.py` y después `backend\app\cli\garmin_details.py`, desde la carpeta principal, con `.venv`. **Nunca `--borrar-eliminadas`.** Si falla, sigue con lo guardado y dilo, con la fecha de la última sincronización.
2. El objetivo vigente y su ritmo salen del plan (`textos.objetivo`, `training_plan.resolver()` del backend): no los des por sabidos.
3. Lee, desde la revisión anterior (o desde el 30/11 en la primera): actividades y **parciales** (`garmin_data.leer_todo()` del backend: `actividades` y `detalles`), recuperación (`diario`), las **Notas** y el plan.

## 2. Preguntas

Antes de concluir, pregunta **en un solo mensaje** solo lo que los datos no digan: cómo se sintió, si podía haber seguido, dolor o cargazón (dónde y desde cuándo) y rozaduras. No pidas kilómetros ni ritmos que ya estén en los datos.

## 3. Señales

Cada una, **bien**, **dudosa**, **mal** o **sin datos**. No rellenes con suposiciones.

| Señal | Qué se mira |
|---|---|
| Constancia | Sesiones y kilómetros hechos frente a lo previsto, por semana |
| Tiradas largas | Si se han hecho y cómo han ido |
| Ritmo de media | En los finales a ritmo de media y en la carrera de entrenamiento: ritmo de los parciales, esfuerzo y terreno |
| Recuperación | Sueño, pulso en reposo, VFC y sensaciones de los días siguientes |
| Dolor y molestias | Lo que cuente el usuario y lo que esté en Notas |

## 4. Resultado

- Una tabla breve con las señales y **una** recomendación: **mantener** el objetivo, **volver al de reserva** o **esperar** a la siguiente revisión. El de reserva es el objetivo anterior al vigente; si no está claro, pregúntalo.
- Una sola sesión, buena o mala, no decide.
- Di qué se mirará en la siguiente.

## Límites

- La revisión **no cambia** el plan ni el objetivo: se proponen y los aprueba el usuario. Si los aprueba, sigue las reglas `plan.md` y `coherencia.md`.
- No se escribe nada en Garmin Connect.
- Con dolor que no se va, que va a más o que cambia la forma de correr: recomienda parar la carrera y consultar a un profesional sanitario. No es consejo médico.
- Los datos de la revisión se enseñan en el chat; no van a git, specs, changelog ni servicios externos (regla `privacidad.md`).
