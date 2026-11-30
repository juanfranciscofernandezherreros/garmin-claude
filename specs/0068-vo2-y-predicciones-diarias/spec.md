# 0068 — VO2 máx. y predicciones de carrera por día (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-30
- **Tipo:** funcionalidad
- **Afecta a:** `garmin_sync.py` (`rendimiento()`), gráficas de VO2 y de predicciones de Forma (`build_dashboard.py`, `FormaPantalla.kt`), comentarios y documentación
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

El VO2 máx. se guarda por semana y las predicciones de carrera por mes. Cuando Garmin sube el VO2 después de una carrera, Forma no lo enseña hasta que cambia el valor de la semana, y parece que no se ha actualizado. El usuario quiere las gráficas por día.

## Objetivo

Las gráficas de VO2 máx. y de predicciones de carrera de Forma tienen un punto por día, y el número grande es el último valor del día que da Garmin.

## Alcance

**Incluye:**
- `garmin_sync.py` pide a Garmin el VO2 del último año por día (`aggregation="daily"`) y las predicciones del último año por día (`"daily"`), más la de hoy como hasta ahora. Probado solo leyendo: Garmin da los dos en el mismo formato que ahora (el VO2, los días en que lo calcula; las predicciones, todos los días).
- Las gráficas solo pintan los puntos sueltos cuando hay pocos (60 o menos); con más, solo la línea, para que se lea. En el dashboard y en la app nativa.
- Una sincronización al terminar, para que Supabase tenga ya la serie diaria.
- Comentarios y documentación que dicen «semanal» o «mensual».

**No incluye:**
- Cambiar los cálculos: «en 3 meses», «en un año» y el «cambio en 8 semanas» del Resumen se siguen calculando igual, ahora sobre la serie diaria.
- Cambiar el formato de `datos.json` (la app nativa recibe la misma serie, con más puntos).
- Compilar ni instalar las apps en el móvil.
- La app del reloj.

## Criterios de aceptación

- [x] CA1 — Tras sincronizar, `vo2max` y `predicciones` de Supabase tienen valores diarios del último año.
- [x] CA2 — En Forma, el VO2 grande es el último valor diario y las dos gráficas tienen un punto por día, legibles (sin puntos sueltos con más de 60 valores).
- [x] CA3 — La app nativa pinta las gráficas igual (`FormaPantalla.kt`); `comprobar.py android` en OK.
- [x] CA4 — `build_dashboard.py` da todo en OK; Forma revisada en escritorio y a 375 px, sin scroll horizontal ni errores de consola; el Resumen sigue dando el cambio del VO2 en 8 semanas.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- `rendimiento()` de `garmin_sync.py`: `get_max_metrics_range(y0, hoy, aggregation="daily")` y `get_race_predictions(y0, hoy, "daily")`. Dos llamadas, como ahora: no hay bucle ni pausas nuevas.
- `datos_dashboard.py` no cambia: ya lee `calendarDate` y los mismos campos; solo se corrige el comentario.
- `build_dashboard.py`: en las llamadas a `line()` de VO2 y predicciones, `dots: V.length<=60`. `FormaPantalla.kt`: `puntos = serie.size <= 60`.
- Alternativa descartada (primera versión de esta spec): una línea con el VO2 de la última carrera. Con la serie diaria ya no hace falta.

## Riesgos y datos sensibles

- La primera sincronización tras el cambio sustituye la serie semanal por la diaria (una fila por métrica en `garmin.metricas`); no se pierde nada que Garmin no vuelva a dar.
- Valores de salud: no van a la spec, al changelog ni a los commits.

## Verificación

Sincronizar (sin `--borrar-eliminadas`), contar los puntos diarios en Supabase, regenerar y revisar Forma y Resumen en el navegador (escritorio y 375 px); `comprobar.py android`.

## Registro de cambios de la spec

- 2026-11-30 — creada (línea del VO2 de la última carrera).
- 2026-11-30 — cambiada a petición del usuario: gráficas diarias de VO2 y predicciones en lugar de la línea de la última carrera.
- 2026-11-30 — aprobada por el usuario e implementada.
