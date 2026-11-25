# 0025 — Sincronizar desde el último día descargado hasta hoy (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-25
- **Tipo:** corrección
- **Afecta a:** `garmin_sync.py`, skill `actualizar-dashboard`, `Actualizar dashboard.bat` (solo el texto si hace falta)
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

`garmin_sync.py` solo vuelve a descargar los últimos 3 días (salvo en la primera ejecución). Si pasan más de 3 días sin sincronizar, los días intermedios no se descargan nunca y el dashboard tiene huecos (sueño, VFC, pasos, estrés…).

## Objetivo

Al actualizar el dashboard (con la skill `actualizar-dashboard` o con `Actualizar dashboard.bat`) se descargan todos los días desde el último que hay en `data/` hasta hoy, sin tener que calcular nada a mano.

## Alcance

**Incluye:**
- `garmin_sync.py` calcula por defecto el número de días a partir del último día descargado en `data/stats/`, con un mínimo de 3 (Garmin completa los datos tarde).
- Pausa corta entre días cuando la recuperación es larga, para no saturar la API.
- `--days` y `--since` siguen funcionando igual y mandan sobre el cálculo automático.
- La salida y `sync.log` dicen desde qué día se ha sincronizado.
- La skill `actualizar-dashboard` explica que rellena huecos, cómo comprobar el último día descargado y cómo forzar un rango.

**No incluye:**
- Rellenar huecos antiguos que estén en medio del histórico (solo desde el último día hasta hoy).
- Cambios en `garmin_details.py`, que ya es idempotente.

## Criterios de aceptación

- [x] CA1 — Sin argumentos, si el último día de `data/stats/` es hace N días (N ≥ 3), `garmin_sync.py` descarga N+1 días (del último día a hoy). Si N < 3, descarga 3.
- [x] CA2 — Sin datos previos, sigue descargando 90 días, como hoy.
- [x] CA3 — `--days` y `--since` tienen prioridad sobre el cálculo automático.
- [x] CA4 — La salida por pantalla y `sync.log` indican la fecha de inicio y el número de días.
- [x] CA5 — La skill `actualizar-dashboard` describe el nuevo comportamiento y cómo forzar un rango.
- [x] CA6 — Una ejecución real termina en `Sync OK` y el dashboard se genera sin avisos.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- Nueva función `ultimo_dia()` en `garmin_sync.py`: el nombre de fichero `AAAA-MM-DD.json` más reciente de `data/stats/` (o `None`).
- `days = args.days or (90 si no hay datos, si no max(3, (hoy − último).days + 1))`. `--since` sigue recalculando `days`.
- Si `days > 3`, `time.sleep(0.3)` entre días (misma pausa que `garmin_details.py`).
- Se usa `data/stats/` como referencia porque todos los días tienen ese fichero; alternativa descartada: guardar la fecha en un fichero aparte (otro estado que mantener).

## Riesgos y datos sensibles

- Una ausencia muy larga hace muchas llamadas: se mitiga con la pausa y con que los errores de un día se registran sin parar el proceso.
- No se tocan ni borran ficheros de `data/`; solo se escriben los días que faltan.
- Ningún dato personal en la spec ni en el log (solo fechas y número de días).

## Verificación

- CA1–CA3: probar el cálculo con fechas simuladas (función pura) y con `--days`/`--since`.
- CA4: leer la salida y `Get-Content sync.log -Tail 5`.
- CA5: leer `SKILL.md`.
- CA6: ejecución real con la skill `actualizar-dashboard` y `verificar-dashboard`.

## Registro de cambios de la spec

- 2026-11-25 — creada.
- 2026-11-25 — aprobada por el usuario; en curso.
- 2026-11-25 — cerrada: criterios verificados y backlog revisado.
