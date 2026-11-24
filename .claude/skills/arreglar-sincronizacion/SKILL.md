---
name: arreglar-sincronizacion
description: Diagnostica y corrige fallos de la sincronización con Garmin y de la tarea programada (login caducado, PermissionError en los logs, datos que faltan, la tarea que no se ejecuta). Úsalo cuando la sincronización falle, cuando sync.log tenga errores o cuando el dashboard tenga días sin datos.
---

# Arreglar la sincronización

## Cuándo usarlo

- `garmin_sync.py` o `garmin_details.py` terminan con error.
- `sync.log` o `sync_output.log` muestran `PermissionError`, `WARNING` repetidos o un traceback.
- El dashboard no muestra actividades de los últimos días.
- La tarea `GarminDailySync` no ha generado datos a las 07:00.

## Diagnóstico en este orden

1. **Log reciente:**

   ```powershell
   Get-Content sync.log -Tail 40
   Get-Content sync_output.log -Tail 40
   ```

2. **Tarea programada:**

   ```powershell
   Get-ScheduledTaskInfo -TaskName GarminDailySync | Format-List LastRunTime, LastTaskResult, NextRunTime
   ```

   `LastTaskResult = 0` significa que la última ejecución fue bien. Cualquier otro valor es un fallo.

3. **Probar a mano**, con el mismo `.bat` que usa la tarea:

   ```powershell
   cmd /c "C:\Develop\garmin-claude\run_sync.bat"
   Get-Content C:\Develop\garmin-claude\sync_output.log
   ```

## Causas conocidas

| Síntoma | Causa | Solución |
|---|---|---|
| `PermissionError` sobre `sync.log` | Otro proceso tiene el fichero abierto, o los scripts vuelven a escribir en el log de consola | `run_sync.bat` ya manda la salida a `sync_output.log`. Comprueba que el `.bat` no ha vuelto a redirigir a `sync.log`. |
| `No hay tokens. Ejecuta primero garmin_login.py` | Los tokens han caducado o faltan | El usuario debe ejecutar `garmin_login.py` él mismo. Tú no pidas ni guardes la contraseña. |
| `Sync` falla pero `Details` funciona | Error de API de Garmin en una petición | Reintenta en unos minutos. Si persiste, mira el mensaje exacto en el log. |
| `WARNING ... <metodo> <fecha>` | Garmin no tiene ese dato ese día | Normal en días sin reloj puesto. Solo es un problema si se repite en todos los días recientes. |
| Días sin datos en `stats`, `sleep` o `hrv` | Los últimos días se completan tarde | `garmin_sync.py` vuelve a bajar los últimos 3 días. Espera a la siguiente ejecución o usa `backfill_stats.py` con la fecha. |
| La tarea no corre | Equipo apagado a las 07:00 o tarea deshabilitada | Revisa `Get-ScheduledTask -TaskName GarminDailySync` y `Enabled`. |

## Arreglo

1. Corrige la causa en el fichero correspondiente (`garmin_sync.py`, `garmin_details.py`, `run_sync.bat`, etc.).
2. Vuelve a ejecutar la sincronización a mano y revisa `sync_output.log`.
3. Regenera el dashboard con el skill `actualizar-dashboard` (solo el paso de generación) y verifica con `verificar-dashboard`.
4. Documenta el problema y su solución en la sección 10 de [ARQUITECTURA.md](../../../ARQUITECTURA.md), y en el README si afecta al uso.

## No hacer

- No borres `sync.log` para «limpiarlo» sin preguntar: es el historial.
- No cambies `.gitignore` para incluir logs o tokens.
- No cambies la hora de la tarea programada sin confirmación.
