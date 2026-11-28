---
name: arreglar-sincronizacion
description: Diagnostica y corrige fallos de la sincronización con Garmin (login caducado, PermissionError en los logs, datos que faltan, errores de la API). Úsalo cuando la sincronización falle, cuando sync.log tenga errores o cuando el dashboard tenga días sin datos.
---

# Arreglar la sincronización

## Cuándo usarlo

- `garmin_sync.py` o `garmin_details.py` terminan con error.
- `sync.log` o `sync_output.log` muestran `PermissionError`, `WARNING` repetidos o un traceback.
- El dashboard no muestra actividades de los últimos días.

## Diagnóstico en este orden

1. **Log reciente:**

   ```powershell
   Get-Content sync.log -Tail 40
   Get-Content sync_output.log -Tail 40
   ```

2. **Probar a mano**, con el lanzador sin ventana:

   ```powershell
   cmd /c "C:\Develop\garmin-claude\run_sync.bat"
   Get-Content C:\Develop\garmin-claude\sync_output.log
   ```

## Causas conocidas

| Síntoma | Causa | Solución |
|---|---|---|
| `no se puede conectar con Supabase` | Sin red, proyecto pausado o `SUPABASE_DB_URL` mal | Comprueba la red y el estado del proyecto en el panel de Supabase. La cadena la corrige el usuario en `.env`; no la muestres. |
| `PermissionError` sobre `sync.log` | Otro proceso tiene el fichero abierto, o los scripts vuelven a escribir en el log de consola | `run_sync.bat` ya manda la salida a `sync_output.log`. Comprueba que el `.bat` no ha vuelto a redirigir a `sync.log`. |
| `No hay tokens. Ejecuta primero garmin_login.py` | Los tokens han caducado o faltan | El usuario debe ejecutar `garmin_login.py` él mismo. Tú no pidas ni guardes la contraseña. |
| `Sync` falla pero `Details` funciona | Error de API de Garmin en una petición | Reintenta en unos minutos. Si persiste, mira el mensaje exacto en el log. |
| `WARNING ... <metodo> <fecha>` | Garmin no tiene ese dato ese día | Normal en días sin reloj puesto. Solo es un problema si se repite en todos los días recientes. |
| Días sin datos en `stats`, `sleep` o `hrv` | Los últimos días se completan tarde | `garmin_sync.py` vuelve a bajar los últimos 3 días. Espera a la siguiente ejecución o usa `backfill_stats.py` con la fecha. |

## Arreglo

1. Corrige la causa en el fichero correspondiente (`garmin_sync.py`, `garmin_details.py`, `run_sync.bat`, etc.).
2. Vuelve a ejecutar la sincronización a mano y revisa `sync_output.log`.
3. Regenera el dashboard con el skill `actualizar-dashboard` (solo el paso de generación) y verifica con `verificar-dashboard`.
4. Documenta el problema y su solución en la sección 10 de [ARQUITECTURA.md](../../../ARQUITECTURA.md), y en el README si afecta al uso.

## No hacer

- No borres `sync.log` para «limpiarlo» sin preguntar: es el historial.
- No cambies `.gitignore` para incluir logs o tokens.
