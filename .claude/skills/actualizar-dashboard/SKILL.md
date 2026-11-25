---
name: actualizar-dashboard
description: Sincroniza Garmin desde el último día descargado hasta hoy, descarga los detalles nuevos y regenera dashboard.html. Úsalo cuando el usuario pida actualizar, sincronizar, refrescar o regenerar el dashboard, o tras un cambio en el código que afecte a los datos.
---

# Actualizar el dashboard

## Cuándo usarlo

- El usuario pide «actualiza», «sincroniza», «regenera» o «refresca» el dashboard.
- Después de cambiar `build_dashboard.py`, `coach.py`, `ui/mobile.*` o el plan, para ver el resultado.

## Pasos

0. Levanta la base de datos PostgreSQL (spec 0031). Si Docker no está arrancado, avisa al usuario y sigue: el dashboard no depende de ella.

   ```powershell
   .\.venv\Scripts\python.exe cargar_bd.py --preparar
   docker compose up -d --wait
   ```

1. Si el usuario quiere datos nuevos de Garmin, ejecuta la sincronización completa. Si solo quiere regenerar tras un cambio de código, salta al paso 3.

   ```powershell
   .\.venv\Scripts\python.exe garmin_sync.py
   .\.venv\Scripts\python.exe garmin_details.py
   ```

   `garmin_sync.py` descarga solo los días que faltan: desde el último día que hay en `data/stats/` hasta hoy (como mínimo los 3 últimos, porque Garmin completa los datos tarde; 90 días si no hay datos). Así no quedan huecos aunque lleve días sin sincronizar. La primera línea de la salida dice desde qué fecha sincroniza (spec 0025).

   Para saber cuál es el último día descargado antes de empezar:

   ```powershell
   Get-ChildItem data\stats\*.json | Sort-Object Name | Select-Object -Last 1 -ExpandProperty BaseName
   ```

   Para forzar un rango (por ejemplo, si falta un día antiguo en medio del histórico):

   ```powershell
   .\.venv\Scripts\python.exe garmin_sync.py --since 2026-11-01
   .\.venv\Scripts\python.exe garmin_sync.py --days 10
   ```

   Después, si la base de datos está arriba, carga lo descargado (no duplica nada):

   ```powershell
   .\.venv\Scripts\python.exe cargar_bd.py
   ```

   Para consultarla: `docker compose exec bd psql -U garmin garmin` (tablas `actividades`, `diario`, `pesos`, `metricas` y `cargas`).

2. Revisa que no haya errores en `sync.log` (los nuevos están al final):

   ```powershell
   Get-Content sync.log -Tail 20
   ```

   Un `WARNING` puntual es normal (por ejemplo, un día sin datos de SpO2). Si hay un error en `Sync` o en `activities`, avisa al usuario antes de seguir. Si el token ha caducado, pídele que ejecute `garmin_login.py` él mismo.

3. Genera el dashboard:

   ```powershell
   .\.venv\Scripts\python.exe build_dashboard.py
   ```

   La salida debe ser `dashboard.html generado: N actividades, X KB`. Si aparece «Aviso: no se pudo generar el resumen del entrenador», el Resumen ha fallado: lee el mensaje y corrígelo en `coach.py` antes de dar la tarea por terminada.

   La generación escribe también `apk/www/index.html` (spec 0032) y `android/app/src/main/assets/datos.json` (spec 0033, necesita Node): la web y las dos apps quedan con los mismos datos.

4. Compila la APK con ese dashboard (si hay un móvil conectado por USB con depuración, se instala sola):

   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File apk\compilar.ps1
   ```

   Código 3: faltan Node, Java o el SDK de Android; dilo y sigue. Código 1: ha fallado la compilación; enseña el error. Si el usuario solo quería ver el dashboard en el ordenador, puedes saltar este paso, pero díselo: la app se queda con el dashboard anterior.

5. Compila la app nativa en Kotlin con esos datos (mismos códigos de salida que el paso 4):

   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File android\compilar.ps1
   ```

6. Verifica con el skill `verificar-dashboard`.

## Qué decir al usuario

- Desde qué día se ha sincronizado y cuántos días.
- Cuántas actividades hay y si había nuevas.
- Si el dashboard se ha generado sin avisos.
- Si hubo algún error, cuál es y si está resuelto.

No pegues datos de salud ni de peso en el mensaje; basta con los números de actividades.

## No hacer

- No ejecutes los scripts de `scripts/entrenamientos/` ni de `scripts/material/` como parte de esta tarea. Escriben en Garmin.
- No borres `data/` ni `.garmin_tokens`.
- No hagas commit ni push: el usuario debe pedirlo.
