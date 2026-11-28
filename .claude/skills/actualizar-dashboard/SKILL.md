---
name: actualizar-dashboard
description: Sincroniza Garmin desde el último día descargado hasta hoy, descarga los detalles nuevos y regenera dashboard.html. Úsalo cuando el usuario pida actualizar, sincronizar, refrescar o regenerar el dashboard, o tras un cambio en el código que afecte a los datos.
---

# Actualizar el dashboard

## Cuándo usarlo

- El usuario pide «actualiza», «sincroniza», «regenera» o «refresca» el dashboard.
- Después de cambiar `build_dashboard.py`, `coach.py`, `ui/mobile.*` o el plan, para ver el resultado.

## Pasos

Los datos de Garmin y el plan están en Supabase (specs 0040 y 0041): hace falta conexión y `SUPABASE_DB_URL` en `.env`. No hace falta Docker.

1. Si el usuario quiere datos nuevos de Garmin, ejecuta la sincronización completa. Si solo quiere regenerar tras un cambio de código, salta al paso 3.

   ```powershell
   .\.venv\Scripts\python.exe garmin_sync.py
   .\.venv\Scripts\python.exe garmin_details.py
   ```

   `garmin_sync.py` guarda cada respuesta directamente en Supabase, sin ficheros y sin duplicar. Descarga desde el último día guardado hasta hoy (como mínimo los 3 últimos, porque Garmin completa los datos tarde; 90 días si no hay datos). La primera línea de la salida dice desde qué fecha sincroniza (spec 0025) y la última, cuántos registros ha guardado. `garmin_details.py` baja el detalle de las actividades que aún no lo tengan.

   Para forzar un rango (por ejemplo, si falta un día antiguo en medio del histórico):

   ```powershell
   .\.venv\Scripts\python.exe garmin_sync.py --since 2026-11-01
   .\.venv\Scripts\python.exe garmin_sync.py --days 10
   ```

   Si el usuario apunta un pesaje a mano: `.\.venv\Scripts\python.exe datos_bd.py peso AAAA-MM-DD KG` (también `pesos` y `quitar-peso AAAA-MM-DD`).

2. Revisa que no haya errores en `sync.log` (los nuevos están al final):

   ```powershell
   Get-Content sync.log -Tail 20
   ```

   Un `WARNING` puntual es normal (por ejemplo, un día sin datos de SpO2). Si hay un error en `Sync` o en `activities`, avisa al usuario antes de seguir. Si el token ha caducado, pídele que ejecute `garmin_login.py` él mismo.

3. Genera el dashboard. Lee todo de Supabase; si no puede, se para con un mensaje y el `dashboard.html` anterior se conserva:

   ```powershell
   .\.venv\Scripts\python.exe build_dashboard.py
   ```

   La salida debe ser `dashboard.html generado: N actividades, X KB`. Si aparece «Aviso: no se pudo generar el resumen del entrenador», el Resumen ha fallado: lee el mensaje y corrígelo en `coach.py` antes de dar la tarea por terminada.

   La generación escribe también `apk/www/index.html` (spec 0032) y `android/app/src/main/assets/datos.json` (spec 0033, necesita Node): la web y las dos apps quedan con los mismos datos.

4. Verifica con el skill `verificar-dashboard`.

Para que la pestaña Notas funcione, el dashboard se abre con `Abrir dashboard.bat`, no con el fichero suelto.

## Qué decir al usuario

- Desde qué día se ha sincronizado y cuántos días.
- Cuántas actividades hay y si había nuevas.
- Si el dashboard se ha generado sin avisos.
- Si hubo algún error, cuál es y si está resuelto.

No pegues datos de salud ni de peso en el mensaje; basta con los números de actividades.

## No hacer

- No ejecutes los scripts de `scripts/entrenamientos/` ni de `scripts/material/` como parte de esta tarea. Escriben en Garmin.
- No borres `.garmin_tokens`, ni `data/` (ya no se usa) sin que el usuario lo confirme.
- No hagas commit ni push: el usuario debe pedirlo.
