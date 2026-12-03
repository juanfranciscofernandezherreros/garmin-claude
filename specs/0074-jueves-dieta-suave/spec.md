# 0074 — Los jueves, día «Suave» de comida (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-12-03
- **Tipo:** funcionalidad
- **Afecta a:** `nutDay()` y `NUT` de `ui/plan.js`; `CUANDO_NUT` de `ui/nutricion.js`; pestañas Nutrición, Hoy y Agenda (ficha del día) y la app nativa a través de `datos.json`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

El tipo de día de comida sale solo de la sesión: un rodaje o una clase de DIF dan «Medio» (~2100 kcal). Los jueves son los días con menos movimiento del usuario y quiere que sean siempre días «Suave» (1800–1900 kcal). Hoy la mayoría de los jueves ya son «Suave» porque son de descanso, pero los que llevan un rodaje opcional salen «Medio» (por ejemplo, 03/12, 24/12 y 31/12).

## Objetivo

Todos los jueves salen como día «Suave» de comida, salvo que ese jueves haya una sesión dura (series o umbral, tirada larga o carrera), que sigue siendo «Duro» para no llegar sin energía a lo que más cuenta para la media.

## Alcance

**Incluye:**
- En `nutDay()`, un jueves sin sesión dura es `easy` («Suave»), sea cual sea la sesión.
- Las reglas sin déficit no cambian: en semana de carrera y en los periodos de `textos.sin_deficit` (Navidad), el jueves es «Suave» con sus +300 kcal, como cualquier otro día sin déficit.
- `CUANDO_NUT` dice que los jueves son «Suave».
- La app nativa lo recibe sola (lee `comida` de `datos.json`, generado con `ui/plan.js`): sin cambios en Kotlin.

**No incluye:**
- Cambiar las sesiones de los jueves ni los kilómetros del plan.
- Cambiar las calorías de cada tipo de día.

## Criterios de aceptación

- [x] CA1 — Un jueves con rodaje, DIF, fuerza o descanso sale «Suave»; un jueves con sesión `q`, `l` o `r` sigue «Duro»; los demás días no cambian.
- [x] CA2 — El jueves 03/12 sale «Suave» en Hoy y en la Agenda; el 24/12 y el 31/12, «Suave» sin déficit (Navidad).
- [x] CA3 — La tarjeta de tipos de día de Nutrición dice que los jueves son «Suave».
- [x] CA4 — `comprobar.py coherencia`, `android` y la generación (`plan`, `dashboard`, `navegador`, `servidor`) en OK; en el navegador, consola sin errores y sin scroll horizontal a 375 px.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». (Fijo en todas las specs.)

## Diseño

- `ui/plan.js`, `nutDay(k,p)`: se calcula el tipo por la sesión, como ahora, y después, si el día es jueves (`new Date(k+'T12:00').getDay()===4`) y el tipo no es `hard`, pasa a `easy`. Una constante `DIA_SUAVE_NUT=4` con su comentario, para no dejar el número suelto.
- `ui/nutricion.js`, `CUANDO_NUT.easy`: «Pilates, descanso, días libres y los jueves (salvo series, tirada larga o carrera)».
- Alternativa descartada: guardar los jueves en el plan (`textos`) como dato. Es una regla fija de la semana tipo del usuario, y `dayPlan()` ya guarda la semana tipo en el código.

## Riesgos y datos sensibles

- El balance semanal de calorías de Nutrición baja un poco las semanas con rodaje en jueves. Es lo que pide el usuario. El texto «Media semanal con déficit: ~2100 kcal» es aproximado y no cambia.
- No hay datos personales en el cambio.

## Verificación

- CA1: `nutDay()` ejecutado con Node sobre el plan generado, para un jueves con cada tipo de sesión y para otros días.
- CA2 y CA3: dashboard en `127.0.0.1:5182` tras pasarlo, en Hoy, Agenda (ficha del 03/12, 24/12 y 31/12) y Nutrición.
- CA4: comprobaciones y navegador en escritorio y móvil.

## Registro de cambios de la spec

- 2026-12-03 — creada como borrador a petición del usuario («los jueves serán días suaves de dieta»).
- 2026-12-03 — aprobada por el usuario.
- 2026-12-03 — implementada, verificada y cerrada.
