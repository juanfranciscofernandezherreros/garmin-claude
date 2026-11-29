# 0056 — El plan sin contradicciones (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-29
- **Tipo:** corrección y datos
- **Afecta a:** plan en Supabase (`textos`, `detalle`, `semanas`, `dias`), `ui/plan.js`, `ui/nutricion.js`, `coach.py`, `comprobar.py` y documentación
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Una revisión de las 22 semanas encontró textos que contradicen el calendario, ritmos de carrera incompatibles con el objetivo y un Resumen que habla de sesiones ya pasadas. La causa principal: muchas frases son fijas y no miran qué toca de verdad.

## Objetivo

Lo que dice cada texto coincide con el calendario y con el objetivo de 2:10, y sigue coincidiendo cuando el plan cambie.

**Decisión del usuario:** ante una contradicción mandan el calendario y el objetivo de 2:10.

## Alcance

### A. Ritmos de carrera (plan)

| Carrera | Ahora | Quedaría |
|---|---|---|
| Media, km 1–3 | 6:25 /km, entra en calor | **6:20 /km**, entra en calor |
| Media, km 4–18 | Ritmo objetivo (~6:15 /km, se ajustará en marzo) | **Ritmo objetivo, 6:08 /km** (se confirma en marzo) |
| Media, km 19–21 | Lo que quede | **Mantén 6:08 /km; más rápido solo si te sobra** |
| 16K | ~6:25 /km los primeros 10 km; si vas bien, los últimos 6 km a 6:15 | **~6:05–6:10 /km, ensayo del ritmo de media. Si te cuesta, 6:15** |
| MiniTragamillas | ritmo de umbral (5:55–6:05 /km) | ritmo de umbral (**5:50–6:00 /km**) |
| Alcobendas, objetivo | Se recalibra con tu tiempo de Zara. Circuito rápido: +22 m / −115 m | **Sal a ~5:40 /km y ajusta por sensaciones. En llano rondarías 57–58 min; la bajada ayuda (+22 m / −115 m)** |
| Alcobendas, salida | Km 1–2 unos 10–15 s/km más lento que el objetivo | **Km 1–2 sin lanzarte, aunque la bajada empuje** |
| Alcobendas, centro | Ritmo objetivo estable, FC 162–168 | **Ritmo estable por sensaciones; no te guíes por el pulso** |

Con los tiempos propuestos para la media, la cuenta sale en **2:10:01**. El 16K queda bastante más rápido que antes: es lo que ya dicen la semana y la pestaña Plan.

### B. Kilómetros y tipo de día (plan)

| Qué | Ahora | Quedaría |
|---|---|---|
| Miércoles 31/3 (4 x 400) | 4 km; semana de 32,1 | **6 km**; semana de **34,1** |
| Miércoles 14/4 (6 x 200) | 4 km y sin ritmo; semana de 20 | **6 km**, «6 x 200 m relajados a 5:00–5:15 /km»; semana de **22** |
| Miércoles 7/4 | Cuenta como series (día duro) | **Rodaje suave opcional de 5 km** (día medio) |

No se añade entrenamiento: los totales pasan a contar el calentamiento y el enfriamiento de esas sesiones. El martes de cada semana queda igual.

### C. Textos fijos

| Dónde | Quedaría |
|---|---|
| Día 29/11 | «El lunes empieza la semana de 23,5 km con gimnasio suave y 1 h de rodaje: llega con las piernas descansadas» |
| Clave «Bajadas controladas» | Empiezan en la **semana 6** (no en la 2). Zara baja «unos 144 m (cotas oficiales)», no 158 |
| Clave «Carga realista» | «Pico de 42 km con **hasta** 4 días de carrera» |
| Clave «Semana tipo» | Añadir: «Del 30/11 al 13/12 manda lo dictado: se corre lunes, miércoles y sábado, más la carrera» |
| Fase Base | Tiradas de **11–15 km** (no 12–16) |
| Fase Específica | Tiradas de **14–20 km** (no 17–20) |
| Nutrición, cuándo toca | Duro: «Series o umbral, tirada larga y carrera» · Medio: «Rodajes, activaciones, funcional, fuerza y cycling» · Suave: «Pilates, descanso y días libres» |

### D. Frases que miran el calendario

Las frases que anuncian otro día dejan de ser fijas: se rellenan con la sesión real de ese día.

| Sesión | Ahora | Quedaría |
|---|---|---|
| Día libre | «…el lunes hay funcional y el miércoles series…» | «Que sea suave. Mañana: *sesión real*. Nada de clases de funcional» |
| Pilates | «…antes de la tirada larga del sábado…» | «Suelta el cuerpo sin cargarte. Mañana: *sesión real*» |
| Sábado de gimnasio | «…no hay tirada larga… el lunes hay funcional y el miércoles series» | «El sábado queda libre para el gimnasio» · «Nada de pierna a tope. El miércoles: *sesión real*» |
| Funcional de fuerza | «…El sábado hay tirada larga» | «…El sábado: *sesión real*» |
| Funcional opcional | «…mañana hay series» | «…Mañana: *sesión real*» |
| Funcional del lunes | «el miércoles hay series y el jueves, funcional de fuerza» | «El miércoles: *sesión real*; el jueves: *sesión real*» |

### E. Resumen del entrenador

| Ahora | Quedaría |
|---|---|
| El domingo habla de la semana que termina | El domingo **sin carrera** habla de la semana siguiente |
| Muestra como pendientes sesiones ya pasadas | Las prioridades solo incluyen lo que queda desde ese día |
| La «próxima larga» puede ser una ya pasada | La primera tirada larga con fecha de hoy o posterior |
| «Bajar de 2 h es realista…» | «Garmin suele ser optimista: el objetivo del plan es 2:10» |
| Calcula lo que falta de peso hasta un valor distinto del de Nutrición | El mismo valor que Nutrición (69,5 kg) |

**No incluye:**
- Cambiar qué se entrena, los volúmenes de las demás semanas ni los saltos de carga (ver [backlog.md](backlog.md)).
- Quitar la fuerza del jueves 3/12: **se mantiene**, porque está en el calendario.
- Reescribir textos de días ya pasados, salvo el del 29/11.
- Cambios en las pantallas de la app nativa: recibe los textos corregidos con los datos.

## Criterios de aceptación

- [x] CA1 — Los ritmos de las cuatro carreras quedan como en la tabla A y los de la media suman 2:10.
- [x] CA2 — Los kilómetros y el tipo de día quedan como en la tabla B, y cada semana sigue cuadrando con la suma de sus días.
- [x] CA3 — Los textos de la tabla C quedan como se indica.
- [x] CA4 — En todos los días del plan, ninguna frase anuncia una sesión que no sea la del calendario.
- [x] CA5 — Si se cambia la sesión de un día, las frases que la anuncian cambian solas.
- [x] CA6 — El Resumen cumple la tabla E, probado en un lunes, un miércoles, un viernes, un domingo sin carrera y un domingo con carrera.
- [x] CA7 — `comprobar.py` (plan, dashboard, navegador, apk y android) da OK, sin huecos `{…}` sin rellenar en ningún día.
- [x] CA8 — El plan solo se cambia con `plan_bd.py`, y se puede volver al valor anterior desde su historial.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- `steps()` de `ui/plan.js` recibe la fecha y rellena huecos nuevos (`{manana}`, `{miercoles}`, `{jueves}`, `{sabado}`) con la sesión de `dayPlan()`. `comprobar.py` los admite.
- `coach.py` toma como referencia el lunes siguiente cuando es domingo sin carrera. Los umbrales nuevos se anotan en ARQUITECTURA §5.3.
- **Alternativa descartada:** corregir cada frase a mano. Volvería a pasar con el siguiente cambio del plan.

## Riesgos y datos sensibles

- **Orden de aplicación:** los textos con huecos nuevos solo los entiende el código nuevo. El plan de Supabase se cambia **a la vez** que se pasa el código a la versión principal; antes se prueba todo con una copia del plan, sin escribir.
- El valor anterior de cada fila queda en `garmin.plan_historial`.
- Los ritmos son una guía de entrenamiento, no consejo médico. Se confirman tras Alcobendas y el test VAM.
- Las pruebas del Resumen usan datos inventados.

## Verificación

- CA1–CA3: leer el plan resultante y recalcular el tiempo de la media.
- CA4–CA5: comprobación automática de todos los días y cambio de prueba en una copia del plan.
- CA6: pruebas de `coach.py` con fechas fijas.
- CA7–CA8: `comprobar.py` y `plan_bd.py`.

## Registro de cambios de la spec

- 2026-11-29 — creada en borrador.
- 2026-11-29 — aprobada por el usuario; en curso.
- 2026-11-29 — al probar CA6 se vio que un domingo con tirada larga en el calendario (27/12) no puede saltar a la semana siguiente: se trata como un domingo con carrera.
- 2026-11-29 — cerrada: código en la versión principal, plan escrito, criterios verificados y backlog revisado. Queda anotado en B5 un texto de la semana pico que la revisión inicial no había detectado.
