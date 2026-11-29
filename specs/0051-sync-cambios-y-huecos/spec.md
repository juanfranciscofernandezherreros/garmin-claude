# 0051 — La sincronización recoge cambios y huecos (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-29
- **Tipo:** corrección
- **Afecta a:** `garmin_sync.py`, `garmin_details.py`, `datos_bd.py`, skill `dashboard-al-dia`, ARQUITECTURA y README
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

La sincronización solo añade lo nuevo y repasa los últimos días:
- Una actividad ya guardada no se vuelve a leer: un cambio de nombre, una corrección o un borrado en Garmin no llega.
- Los datos diarios se repasan desde el último día con estadísticas (mínimo 3). Un dato que falló o que Garmin completó antes de ese margen no se vuelve a pedir.
- Si falla un apartado del detalle de una actividad, se guarda incompleto y no se reintenta.

## Objetivo

Con una sincronización normal, sin argumentos, lo que ha cambiado o faltaba en los últimos días queda en Supabase, y la salida dice qué ha cambiado.

## Alcance

**Incluye:**
- **Actividades:** comparar las de los últimos 30 días con las guardadas y actualizar las que hayan cambiado (nombre, tipo, inicio, distancia o duración). Si cambia algo más que el nombre, se vuelve a bajar su detalle.
- **Borradas en Garmin:** por defecto solo se avisa. Se borran de Supabase únicamente con `--borrar-eliminadas`.
- **Datos diarios:** repasar los últimos 7 días en lugar de 3, y volver a pedir los pares día y tipo que falten en los últimos 90 días.
- **Detalle incompleto:** `garmin_details.py` reintenta los apartados que falten, sin volver a bajar los que ya están.
- La salida y `sync.log` indican cuántas actividades se han actualizado, cuántas parecen borradas y cuántos huecos se han rellenado.

**No incluye:**
- Que el dashboard sincronice al abrirse o tenga un botón para sincronizar (0049/B1).
- Cambios en el esquema de Supabase.
- Cambios en las pestañas ni escrituras en Garmin.
- Los pendientes de [backlog.md](backlog.md).

## Criterios de aceptación

- [x] CA1 — Una actividad de los últimos 30 días que difiere en alguno de los campos comparados queda actualizada y conserva sus demás datos; sin diferencias, no se reescribe ninguna.
- [x] CA2 — Si cambia algo más que el nombre, el detalle se vuelve a bajar. Si esa descarga falla, se conserva el anterior.
- [x] CA3 — Una actividad guardada que Garmin ya no devuelve se avisa y no se borra. Solo se borra con `--borrar-eliminadas`.
- [x] CA4 — Si la lista de Garmin falla o llega vacía, no se marca ni se borra ninguna actividad, aunque se use `--borrar-eliminadas`.
- [x] CA5 — Sin argumentos se repasan al menos 7 días y se piden los pares día y tipo que falten en los últimos 90. `--days` y `--since` siguen mandando sobre el número de días.
- [x] CA6 — Un detalle al que le falta un apartado se completa en la siguiente ejecución sin perder los que ya tenía.
- [x] CA7 — La salida y `sync.log` dan los tres recuentos, sin valores de salud ni nombres de actividades.
- [x] CA8 — Una ejecución real termina en `Sync OK`, una segunda ejecución seguida no actualiza ninguna actividad y el dashboard se genera con las comprobaciones en OK.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- La lista de actividades de Garmin ya se pide con una función: se amplía a 30 días como mínimo. Solo hay llamadas extra para las nuevas y las cambiadas.
- La comparación se hace en una función sin efectos sobre esos cinco campos. Comparar la respuesta entera daría cambios falsos con campos que Garmin recalcula.
- Los huecos se calculan con `datos_bd.dias_guardados(tipo)`, desde el primer día guardado de cada tipo. Un hueco es que no haya fila; una respuesta vacía guardada no se vuelve a pedir fuera de los 7 días.
- Un apartado del detalle falta cuando no está su clave (`exercise_sets` solo en las actividades de fuerza).
- `datos_bd.py` gana las funciones para leer las actividades de un periodo, borrar una y listar los detalles incompletos.
- **Alternativa descartada:** volver a bajarlo todo en cada sincronización. Son demasiadas llamadas a Garmin.
- **Alternativa descartada:** borrar automáticamente lo que no devuelva Garmin. Una respuesta parcial podría eliminar datos.

## Riesgos y datos sensibles

- Borrar es irreversible en Supabase: solo con la opción explícita, solo dentro del periodo consultado y nunca con una lista vacía. No se ejecutará con esa opción sin confirmación del usuario.
- Más llamadas a Garmin: se mantiene la pausa de 0,3 s entre peticiones en las recuperaciones largas.
- Un apartado que Garmin no tiene y que siempre da error se reintentará en cada ejecución; el fallo se anota y no para el resto.
- Los avisos identifican las actividades por número y fecha, no por nombre.

## Verificación

- CA1–CA6: pruebas con una API y una base de datos simuladas, sin tocar los datos reales.
- CA7: revisar la salida y el final de `sync.log`.
- CA8: dos ejecuciones reales seguidas y `build_dashboard.py`.

## Registro de cambios de la spec

- 2026-11-29 — creada en borrador.
- 2026-11-29 — aprobada por el usuario; en curso.
- 2026-11-29 — cerrada: criterios verificados y backlog revisado. CA1–CA6 se verificaron con simulaciones; en la ejecución real no hubo cambios, huecos ni detalles incompletos.
