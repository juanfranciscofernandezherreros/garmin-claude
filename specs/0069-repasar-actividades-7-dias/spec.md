# 0069 — Repasar siempre las actividades de los últimos 7 días (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-30
- **Tipo:** funcionalidad
- **Afecta a:** `garmin_sync.py` (`sincronizar_actividades()`, resumen de la sincronización); botón «Sincronizar con Garmin», `Actualizar dashboard.bat` y skill `dashboard-al-dia` (que lo usan)
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

La sincronización solo vuelve a pedir una actividad guardada si ha cambiado su nombre, tipo, hora, distancia o duración. Garmin recalcula después otros datos de una actividad (VO2 máx., efecto aeróbico, carga, parciales), y esos cambios no llegan a Supabase. El usuario quiere que cada sincronización traiga todo lo de los últimos 7 días.

## Objetivo

Cada sincronización vuelve a bajar de Garmin, completas, las actividades de los últimos 7 días (resumen y detalle) y las guarda en Supabase, aunque no hayan cambiado. Lo demás sigue igual.

## Alcance

**Incluye:**
- En `sincronizar_actividades()`, las actividades ya guardadas con fecha en los últimos 7 días (hoy incluido) se tratan como cambiadas: se pide `get_activity()` y el detalle (`garmin_details.bajar_detalle()`) y se guardan los dos.
- Constante `VENTANA_REPASO = 7`, junto a las otras ventanas.
- El resumen dice cuántas se han repasado: «…, N actualizadas, M repasadas, …».
- Los datos diarios ya se bajan cada día de los últimos 7 (sin cambios).

**No incluye:**
- Cambiar la ventana de 30 días de cambios y borrados, ni la de 90 de huecos.
- Borrar actividades (`--borrar-eliminadas` sigue igual).
- Cambiar el botón ni la página: solo cambia lo que hace la sincronización y el texto del resumen.
- Las apps del móvil.

## Criterios de aceptación

- [x] CA1 — Tras sincronizar, las actividades de los últimos 7 días tienen en Supabase el resumen y el detalle recién bajados, aunque no hubieran cambiado.
- [x] CA2 — El resumen de la sincronización (consola, `sync.log` y aviso del botón) dice cuántas se han repasado.
- [x] CA3 — Una actividad que falla al repasarse no para la sincronización y conserva lo guardado (se registra el aviso).
- [x] CA4 — `comprobar.py` (servidor y el resto) en OK y `build_dashboard.py` sin avisos; la sincronización sigue tardando poco más que ahora.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- En el bucle de `sincronizar_actividades()`, para una actividad ya guardada dentro del periodo: si su día es posterior a `hoy − 7`, `repasar = True`; entonces se hace lo mismo que con `rehacer` (detalle primero y después el resumen) aunque `distintos` esté vacío, y se cuenta en `actividades_repasadas` (no en `actualizadas`, salvo que también haya cambiado).
- Entre llamadas a Garmin se mantienen las pausas existentes de `bajar_detalle()`.
- Alternativa descartada: bajar todo el último año en cada sincronización (unos 40 minutos).

## Riesgos y datos sensibles

- Más llamadas a Garmin: unas pocas por actividad de la semana (normalmente menos de 10 actividades). Se mantienen las pausas.
- Si una actividad falla al repasarse, se registra y se conserva lo que había (el detalle se guarda antes que el resumen, como ya se hace).
- Sin datos de salud en la spec, el changelog ni los commits.

## Verificación

Sincronizar (sin `--borrar-eliminadas`), comprobar el resumen con las repasadas y la fecha de guardado de sus filas en Supabase; `comprobar.py` y `build_dashboard.py`.

## Registro de cambios de la spec

- 2026-11-30 — creada.
- 2026-11-30 — aprobada por el usuario e implementada.
