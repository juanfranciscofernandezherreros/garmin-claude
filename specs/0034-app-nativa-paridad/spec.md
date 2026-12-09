# 0034 — App nativa igual que la de Cordova: todas las secciones y comprobación de igualdad (SDD)

- **Estado:** sustituida (retirada por la spec 0095)
- **Fecha:** 2026-11-25
- **Tipo:** funcionalidad
- **Afecta a:** `android/` (pantallas Kotlin), `ui/` (lógica común nueva), `build_dashboard.py`, `ui/exportar_app.js`, `comprobar.py`, `android/paridad.json` (nuevo), regla `interfaz.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

La app nativa (spec 0033) solo tiene Hoy, Agenda y Plan, y les faltan tarjetas que sí tiene la de Cordova. Las demás secciones quedaron en un backlog, y nada impide que las dos apps se separen más: la regla permitía «llevarlo a Kotlin o apuntarlo en el backlog».

## Objetivo

Que la app nativa tenga lo mismo que la de Cordova: las siete secciones con sus tarjetas y los mismos números, y que una comprobación automática avise en cuanto vuelvan a diferenciarse.

## Alcance

**Incluye:**
- **Comprobación de igualdad:** `android/paridad.json` lista cada tarjeta del dashboard (título de su `<h2>`) con su sección y su estado (`hecha` o `pendiente`). `comprobar.py android`:
  - da **error** si el dashboard tiene una tarjeta que no está en la lista (una tarjeta nueva sin llevar a la app);
  - da **error** si una tarjeta `hecha` no aparece en el código Kotlin;
  - da **aviso** por cada tarjeta `pendiente`. Al cerrar esta spec no puede quedar ninguna.
- **Una sola lógica para los números:** lo que hoy calcula el JavaScript del dashboard se saca a ficheros comunes de `ui/` (como `ui/plan.js`), que el dashboard incrusta y `exportar_app.js` ejecuta: recuperación y pasos (`ui/salud.js`), y lo que haga falta en cada sección.
- **Secciones, una tarea cada una, verificada en el móvil frente a la de Cordova:**
  1. **Hoy:** valoración de recuperación («¿entreno como está previsto?»), franja «Cómo estás» (sueño, VFC, pulso en reposo y Body Battery) y pasos y calorías.
  2. **Resumen:** entrenador, prioridades, números clave, volumen semanal, cumplimiento, reglas y notas.
  3. **Forma:** umbral de lactato, VO2 máx., predicción de carrera, peso, sueño y VFC de 30 días, pasos y calorías de 30 días, eficiencia y evolución.
  4. **Actividad:** lista con filtro por tipo y detalle de cada actividad (vueltas, zonas, series, gráficas y mejores marcas).
  5. **Agenda y Plan:** las tarjetas que faltan (calendario de actividad, para qué es el plan, ritmos de referencia, cuestas y bajadas, km a km).
  6. **Nutrición:** calorías por tipo de día, gasto y pérdida prevista.
- **Navegación:** las siete secciones del dashboard (Hoy, Resumen, Agenda, Forma, Actividad, Plan, Nutrición) en la app nativa.
- **Regla `interfaz.md`:** un cambio de tarjeta en el dashboard se lleva a la app nativa en el mismo cambio; ya no vale apuntarlo en un backlog.

**No incluye:**
- Widget de pantalla de inicio (0033/B6) y retirar la app de Cordova (0033/B7).

## Criterios de aceptación

- [x] CA1 — `comprobar.py android` falla con una tarjeta nueva del dashboard que no está en `paridad.json`, y con una tarjeta `hecha` que no está en Kotlin (probado con un caso falso).
- [x] CA2 — Hoy: valoración, «Cómo estás» y pasos con los mismos valores que la app de Cordova (capturas en el móvil).
- [x] CA3 — Resumen igual que en Cordova.
- [x] CA4 — Forma igual que en Cordova, con gráficas nativas.
- [x] CA5 — Actividad: lista, filtro y detalle iguales que en Cordova.
- [x] CA6 — Agenda y Plan con todas sus tarjetas.
- [x] CA7 — Nutrición igual que en Cordova.
- [x] CA8 — Siete secciones en la navegación; `paridad.json` sin ninguna tarjeta `pendiente`.
- [x] CA9 — El dashboard no cambia al sacar lógica a `ui/` (mismo HTML de cada sección antes y después); `comprobar.py dashboard`, `navegador`, `reglas`, `specs` y `docs` OK.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec (0033/B1 a B5) están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- **Igualdad comprobable:** los títulos se sacan del código del dashboard con la misma expresión que usa `comprobar.py` (`<h2>` con texto fijo). Los títulos de sección dinámicos (`<h2>${…}`) no cuentan.
- **Lógica común:** cada función que calcula datos se divide en *calcular* (en `ui/*.js`, sin DOM, devuelve un objeto) y *pintar* (en el dashboard). La app recibe el objeto en `datos.json`. Así la web y la app enseñan los mismos números. Se compara el HTML de cada sección antes y después (CA9).
- **Fecha de referencia:** los datos de recuperación se calculan al generar. Si abres la app otro día, verás los de la generación, como pasa con la de Cordova hasta que se actualiza. La app lo dice al pie.
- **Gráficas nativas:** con `Canvas` de Compose, sin librerías externas, con los mismos colores y escalas.
- **Formato de `datos.json`:** cada sección nueva sube `VERSION`/`VERSION_DATOS` a la vez.
- **Se hace poco a poco** (lo pediste así): una sección por tarea, con su verificación en el móvil, en el orden de la lista.

## Riesgos y datos sensibles

- Sacar lógica del dashboard puede romperlo: se compara el HTML de cada sección antes y después.
- `datos.json` crece con la salud diaria y el detalle de actividades; sigue fuera de git.
- Las capturas del móvil llevan datos de salud: se quedan en el scratchpad, no se suben.

## Verificación

- CA1: añadir un `<h2>` falso al código y una tarjeta `hecha` inexistente; `comprobar.py android` debe fallar con los dos motivos.
- CA2–CA7: capturas de la misma sección en la app nativa y en la de Cordova, en el móvil conectado.
- CA8: `comprobar.py android` sin avisos de pendientes.
- CA9: huella del HTML de cada sección antes y después; comprobaciones automáticas.

## Registro de cambios de la spec

- 2026-11-25 — creada y aprobada en el chat («vale, ves haciendo poco a poco»), tal como se propuso: igualar sección a sección y comprobación automática de igualdad.
- 2026-11-25 — T1 y T2 hechas: comprobación de igualdad probada con dos casos falsos; Hoy igualada (valoración, «Cómo estás» y pasos con los mismos números en las dos apps, en el móvil). Hoy pierde en la app nativa las tarjetas que la web no tiene (Resumen del entrenador, pasos de la sesión y «Mañana»): igual quiere decir igual.
- 2026-11-25 — T3 hecha: Resumen igualado (entrenador con «Ver análisis completo», números clave, prioridades, volumen semanal, lo que va bien, a vigilar y notas), comparado en el móvil con la de Cordova. El color de las barras del volumen sale de `volBarras()` en `ui/resumen.js`. «Cumplimiento del plan» se reasigna a Plan (lo pinta `renderPl()`).
- 2026-11-25 — T4 hecha: Forma igualada (umbral con sus tres gráficas, VO2 máx., predicción con su evolución, ritmo, FC y eficiencia en carrera, mejores marcas y récords, sueño y VFC de 30 días y pasos con tabla y gráficas). Cálculos en `ui/forma.js`; el dashboard da la misma huella en Forma (sección, gráficas de pasos y calorías y cuatro distancias de marcas). Números comparados con el dashboard y capturas en el móvil. Gráfica de líneas nativa `Lineas` en `Graficas.kt`.
- 2026-11-25 — T5 hecha: Actividad igualada (periodo y tipo, totales, volumen semanal en km/horas/sesiones, por tipo, calendario, búsqueda, orden, lista de 20 en 20 y detalle con datos, zonas, evolución, vueltas y series). Cálculos en `ui/actividad.js` y tabla de tipos en `ui/tipos.js`; el dashboard da la misma huella en cinco combinaciones de filtros y en el detalle de las 150 actividades. `datos.json` lleva cada periodo × tipo ya calculado. Totales comparados con el dashboard (todo y 30 días) y detalle revisado en el emulador.
- 2026-11-25 — Decisiones durante T5: (1) con seis secciones la barra inferior no cabe: la navegación pasa a una barra superior con el menú ☰, como la de Cordova (adelanta parte de T8); (2) las fichas de día y de actividad se pintan encima de la sección (en un `Surface`), así al volver la lista conserva filtro y posición; (3) `compilar.ps1` (las dos apps) instala en cada dispositivo conectado (`adb -s`), porque con móvil y emulador a la vez `adb install` fallaba; (4) las pruebas de pantalla se hacen en el emulador cuando el móvil está en uso, para no interferir.
- 2026-11-25 — T6 hecha. La Agenda nativa de la 0033 no era la del dashboard (enseñaba el plan de las próximas semanas, que en el dashboard es el calendario de Plan): se rehace como `renderAg()` (días hacia atrás con valoración, actividades, salud, comentario, semanas plegables, «Próximos días» y «Ver 30 días más»), y el Plan nativo pasa a tener todas las tarjetas de `renderPl()` con el calendario mensual. Cálculos en `ui/agenda.js` (`agVerdict()` y datos de los días) y `ui/plan.js` (macrociclo, fases, objetivo, semana actual, cumplimiento, carreras por día, km a km), y formato en `ui/formato.js` (`fN`, `fT`, `fP`, `fD`, `fH`, `fdS`, `lc`, `iso`, `wkOf`, `RUN`): los textos de la Agenda salen idénticos en las dos apps. El dashboard da la misma huella en la Agenda (30 días y todo), el Plan en cuatro meses y las fichas de los 154 días. Revisado en el emulador, incluida la ficha de Zara con su km a km.
- 2026-11-25 — T7 y T8 hechas: Nutrición igualada con `nutricionVista()` de `ui/nutricion.js` (cálculos y textos ya formateados; el dashboard solo los envuelve en HTML y da la misma huella). Siete secciones en el menú ☰ de la app nativa y `android/paridad.json` con 42 de 42 tarjetas (la entrada «Hoy» de Nutrición desaparece: su título ahora es dinámico). Cerrada.
- 2026-12-09 — retirada por la spec 0095: la aplicación que describe se eliminó del producto; esta spec se conserva como historia sin reescribir.
