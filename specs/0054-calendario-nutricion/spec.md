# 0054 — Calendario de comidas en Nutrición (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-29
- **Tipo:** funcionalidad
- **Afecta a:** pestaña Nutrición: `ui/nutricion.js`, `build_dashboard.py`, `ui/exportar_app.js`, `android/` (`NutricionPantalla.kt`, `Datos.kt`, `paridad.json`) y documentación
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Nutrición solo enseña la comida de hoy en resumen y las calorías de la semana en curso. No se puede elegir otro día y ver qué toca comer.

## Objetivo

En Nutrición hay un calendario: se pulsa un día y se ve qué comer ese día.

## Alcance

**Incluye:**
- Un calendario **por meses**, de lunes a domingo, con flechas para cambiar de mes y un botón «Hoy».
- Cada día del plan lleva el color de su tipo (duro, medio o suave) y se puede pulsar. Hoy y el día elegido se distinguen. Una leyenda explica los colores.
- Debajo, el detalle del día elegido: fecha, sesión del plan, calorías, carbohidratos, proteína, grasa, menú comida por comida, la línea de los días sin déficit y el aviso.
- Al abrir la pestaña está elegido hoy. Si hoy está fuera del plan, el primer día del plan que venga o, si no queda ninguno, el último.
- Solo se puede elegir días del plan, y solo se puede ir a meses que tengan alguno.
- El calendario y su detalle **sustituyen** a las tarjetas «Hoy» y «Esta semana» de Nutrición, que dan la misma información.
- Lo mismo en la app nativa.

**No incluye:**
- Menús distintos cada día: se repite el menú de ejemplo del tipo de día, **tres en total** (0053/B1).
- Cambiar la comida de un día a mano o marcar lo que se ha comido. En los días pasados se ve lo que tocaba, no lo comido.
- Cambiar calorías, carbohidratos, menús o qué días son duros, medios o suaves.
- Cambiar la tarjeta «Qué comer hoy» de la pestaña Hoy.

## Criterios de aceptación

- [x] CA1 — El calendario muestra cada mes del plan de lunes a domingo, con cada fecha en su día de la semana y el color de su tipo.
- [x] CA2 — Al pulsar un día se ve su comida, con las mismas cifras y menú que daría «Qué comer hoy» ese día.
- [x] CA3 — Se abre con hoy elegido; «Hoy» vuelve a él. Fuera del plan se aplica la regla del alcance.
- [x] CA4 — Los días fuera del plan no se pueden pulsar y las flechas se desactivan en el primer y el último mes.
- [x] CA5 — En un día sin déficit salen el motivo y qué añadir, sin decir «hoy» si no es hoy.
- [x] CA6 — Se puede usar con el teclado y cada día dice su fecha y tipo sin depender solo del color.
- [x] CA7 — Escritorio, móvil a 375 px y tema oscuro, sin errores en la consola ni scroll horizontal.
- [x] CA8 — La app nativa tiene lo mismo, `paridad.json` está al día, `comprobar.py android` da OK y la app compila.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- `comidaDeHoy()` pasa a servir para cualquier fecha (`comidaDelDia()`), así Hoy y el calendario no pueden dar cosas distintas.
- Una función sin DOM en `ui/nutricion.js` monta las semanas de cada mes; el dashboard y la app solo pintan.
- Los días son botones. El día elegido se guarda mientras la página está abierta.
- La app recibe la comida de cada día del plan en `datos.json`; sube el formato.
- **Alternativa descartada:** una lista de días. Se pidió un calendario.
- **Alternativa descartada:** un calendario semanal. Obliga a muchos clics para ir a otra fecha.

## Riesgos y datos sensibles

- Con tres menús, el calendario se repetirá mucho: puede parecer un plan distinto cada día y no lo es. El aviso se mantiene.
- Si cambia el plan, cambia también la comida de los días, incluidos los pasados.
- Fechas: las semanas empiezan en lunes y se construyen en hora local, para que no se muevan de día.

## Verificación

- CA1–CA5: pruebas en Node de las semanas de cada mes y de la comida por fecha, y revisión en el navegador.
- CA6–CA7: teclado, navegador y `comprobar.py dashboard` y `navegador`.
- CA8: `comprobar.py android` y `apk`, y compilación sin instalar.

## Registro de cambios de la spec

- 2026-11-29 — creada en borrador.
- 2026-11-29 — aprobada por el usuario; en curso.
- 2026-11-29 — al verificar CA7 se vio que Nutrición ya tenía scroll horizontal en móvil antes de este cambio, por la tabla de «Gasto y pérdida prevista»: se mete en un contenedor desplazable.
- 2026-11-29 — cerrada: criterios verificados y backlog revisado. La app nativa se compiló, pero no se instaló ni se vio en un dispositivo.
