# 0052 — Hoy dice de cuándo son sus datos y enseña la sesión (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-29
- **Tipo:** corrección y funcionalidad
- **Afecta a:** pestaña Hoy: `build_dashboard.py`, `ui/salud.js`, `datos_dashboard.py`, `datos_bd.py`, `notas_local.py`, `ui/exportar_app.js`, `android/` (`HoyPantalla.kt`, `Datos.kt`, `paridad.json`) y documentación
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

- Cuando faltan datos de hoy, Hoy enseña los de otro día con textos fijos como «hoy», «anoche» o «el día aún no ha terminado». Según el código, además, sin ninguna señal reciente la recomendación puede salir «Adelante con lo previsto».
- No se ve cuándo se sincronizó Garmin por última vez. La hora de lectura de Supabase no lo dice.
- Para saber qué hay que hacer en la sesión hay que pulsar «Ver sesión».

## Objetivo

En Hoy se sabe de un vistazo de qué día es cada dato, si Garmin está sincronizado y qué hay que hacer en la sesión.

## Alcance

**Incluye:**
1. **Fechas correctas:** cada dato de recuperación, pasos y calorías dice «hoy» o «anoche» solo si lo es; si no, dice su fecha. La frase «el día aún no ha terminado» solo sale con datos de hoy.
2. **Recomendación sin datos:** las señales de pulso en reposo, Body Battery, sueño y VFC solo cuentan si son de hoy. Si no hay ninguna, la tarjeta dice «Sin datos de hoy» en color neutro, sin recomendar nada. Si solo hay algunas, recomienda con ellas y dice cuáles faltan.
3. **Última sincronización:** Hoy muestra el día y la hora de la última sincronización con Garmin (de `garmin.cargas`), con un aviso si no es de hoy o si aún no hay datos de hoy.
4. **Qué hacer:** una tarjeta nueva con los pasos de la sesión que muestra la tarjeta Hoy (la de mañana si la de hoy está hecha), debajo de la recuperación. «Ver sesión» se mantiene.
- Los mismos cambios en la app nativa.

**No incluye:**
- Un botón para sincronizar desde el dashboard (0049/B1).
- Carbohidratos del día, nota rápida y avance de mañana (ver [backlog.md](backlog.md)).
- Cambios en los umbrales de las señales ni en los textos de las sesiones.
- Cambios en la pestaña Resumen ni en `coach.py`.
- Compilar e instalar las apps en el móvil.

## Criterios de aceptación

- [x] CA1 — Con datos solo hasta ayer, ninguna tarjeta de Hoy dice «hoy», «anoche» ni «el día aún no ha terminado» sobre ellos: sale su fecha.
- [x] CA2 — Sin ninguna señal de hoy, la recuperación dice «Sin datos de hoy» en color neutro. Con parte de ellas, recomienda y nombra las que faltan.
- [x] CA3 — Con todas las señales de hoy, la recomendación y los números son los mismos que antes.
- [x] CA4 — Hoy muestra la última sincronización en hora local y avisa si no es de hoy o faltan los datos del día. Sin ninguna sincronización registrada, lo dice y no falla.
- [x] CA5 — La tarjeta «Qué hacer» enseña los mismos pasos que la ficha del día, y cambia a los de mañana cuando la sesión de hoy está hecha. En un día fuera del plan no sale.
- [x] CA6 — Escritorio, móvil a 375 px y tema oscuro, sin errores en la consola ni scroll horizontal.
- [x] CA7 — La app nativa recibe y pinta lo mismo, `paridad.json` está al día y `comprobar.py android` da OK.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- `ui/salud.js` decide qué es de hoy y devuelve esa información; el dashboard y Kotlin solo pintan. `recuperacionDatos(hoy)` y `pasosDatos(hoy)` reciben el día.
- «Anoche» es la fila de sueño y VFC con fecha de hoy (Garmin la fecha al despertar). Hoy también se acepta la de ayer.
- `datos_bd.leer_todo()` añade la fecha de la última fila de `garmin.cargas`, que ya existe; no cambia el esquema.
- Los pasos salen de `steps()` de `ui/plan.js`, el mismo que usa la ficha del día.
- En la app, «hoy» es el día de la generación, como ahora. Cambia el formato de `datos.json`: suben `VERSION` y `VERSION_DATOS`.
- **Alternativa descartada:** poner los pasos dentro de la tarjeta Hoy. Las sesiones de gimnasio son largas y empujarían la recuperación hacia abajo (spec 0008).
- **Alternativa descartada:** usar la hora de lectura de Supabase como hora de sincronización. No dice cuándo se habló con Garmin.

## Riesgos y datos sensibles

- La recomendación cambia cuando faltan datos: es intencionado (CA2). CA3 protege el caso completo.
- La fecha de `garmin.cargas` se guarda con zona horaria: hay que convertirla a hora local.
- Una sincronización con errores sueltos también queda registrada. El aviso de datos del día cubre ese caso.
- Las pruebas usan datos inventados. Ni la spec ni los registros llevan datos de salud.

## Verificación

- CA1–CA3: ejecutar `ui/salud.js` con Node y datos inventados (completos, parciales, de ayer y vacíos), comparando CA3 con la versión actual.
- CA4–CA5: pruebas con datos inventados y revisión en el navegador.
- CA6: navegador y `comprobar.py dashboard` y `navegador`.
- CA7: `comprobar.py android` y `apk`. Lo que no se pueda ver sin compilar la app nativa se dirá.

## Registro de cambios de la spec

- 2026-11-29 — creada en borrador.
- 2026-11-29 — aprobada por el usuario; en curso.
- 2026-11-29 — ajuste de diseño, mismo alcance: `huella()` de `notas_local.py` mira también `garmin.cargas`, que se escribe al final de la sincronización.
- 2026-11-29 — cerrada: criterios verificados y backlog revisado. La app nativa se compiló, pero no se instaló ni se vio en un dispositivo.
