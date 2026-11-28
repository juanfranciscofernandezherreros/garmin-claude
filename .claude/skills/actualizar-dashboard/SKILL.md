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

1b. **Siempre**, tras el paso 1 (también si se salta la sincronización), copia la base local a Supabase y compara los recuentos. Se ejecuta en Git Bash desde la raíz del proyecto. Necesita `SUPABASE_DB_URL` en `.env` (la cadena de conexión completa) y el contenedor `garmin-claude-bd-1` arriba. Si falta la variable, no hagas nada de esto: dilo y sigue con el paso 2.

   ```bash
   SQL=$(mktemp)
   docker exec garmin-claude-bd-1 pg_dump -U garmin -d garmin --data-only --no-owner -t actividades -t diario -t pesos -t metricas -t cargas -t notas \
     | sed -e 's/^COPY public\./COPY garmin./' -e '/setval/d' > "$SQL.datos"
   { echo "BEGIN;"
     echo "TRUNCATE garmin.actividades, garmin.diario, garmin.pesos, garmin.metricas, garmin.cargas, garmin.notas RESTART IDENTITY;"
     cat "$SQL.datos"
     echo "SELECT setval(pg_get_serial_sequence('garmin.cargas','id'), COALESCE((SELECT MAX(id) FROM garmin.cargas), 1));"
     echo "COMMIT;"; } > "$SQL"
   URL=$(grep '^SUPABASE_DB_URL=' .env | head -1 | cut -d= -f2- | tr -d '\r"')
   cat "$SQL" | docker exec -i -e URL="$URL" garmin-claude-bd-1 sh -c 'psql "$URL" -v ON_ERROR_STOP=1 -q' >/dev/null
   echo "carga Supabase: $?"
   docker exec garmin-claude-bd-1 psql -U garmin -d garmin -At -c "select count(*) from actividades union all select count(*) from diario union all select count(*) from pesos union all select count(*) from metricas union all select count(*) from cargas union all select count(*) from notas" > "$SQL.local"
   docker exec -e URL="$URL" garmin-claude-bd-1 sh -c 'psql "$URL" -At -c "select count(*) from garmin.actividades union all select count(*) from garmin.diario union all select count(*) from garmin.pesos union all select count(*) from garmin.metricas union all select count(*) from garmin.cargas union all select count(*) from garmin.notas"' > "$SQL.remoto"
   unset URL
   paste -d' ' <(printf 'actividades\ndiario\npesos\nmetricas\ncargas\nnotas\n') "$SQL.local" "$SQL.remoto" | awk '{ print $1, "local="$2, "supabase="$3, ($2==$3 ? "OK" : "DISTINTO") }'
   rm -f "$SQL" "$SQL.datos" "$SQL.local" "$SQL.remoto"
   ```

   Las seis filas deben salir `OK`. Si la carga falla, la transacción se revierte y Supabase queda como estaba: dilo y enseña el error sin la URL. Si algún recuento sale `DISTINTO`, repite el paso una vez y, si persiste, avisa al usuario. Nunca imprimas el contenido de `SUPABASE_DB_URL`.

2. Revisa que no haya errores en `sync.log` (los nuevos están al final):

   ```powershell
   Get-Content sync.log -Tail 20
   ```

   Un `WARNING` puntual es normal (por ejemplo, un día sin datos de SpO2). Si hay un error en `Sync` o en `activities`, avisa al usuario antes de seguir. Si el token ha caducado, pídele que ejecute `garmin_login.py` él mismo.

3. Genera el dashboard. El plan se lee de Supabase (spec 0040); sin conexión se usa la copia local y sale un aviso con su fecha: díselo al usuario.

   ```powershell
   .\.venv\Scripts\python.exe build_dashboard.py
   ```

   La salida debe ser `dashboard.html generado: N actividades, X KB`. Si aparece «Aviso: no se pudo generar el resumen del entrenador», el Resumen ha fallado: lee el mensaje y corrígelo en `coach.py` antes de dar la tarea por terminada.

   La generación escribe también `apk/www/index.html` (spec 0032) y `android/app/src/main/assets/datos.json` (spec 0033, necesita Node): la web y las dos apps quedan con los mismos datos.

4. Verifica con el skill `verificar-dashboard`.

## Qué decir al usuario

- Desde qué día se ha sincronizado y cuántos días.
- Cuántas actividades hay y si había nuevas.
- El resultado de la comparación local frente a Supabase (paso 1b): las seis tablas en `OK`, o cuáles no cuadran.
- Si el dashboard se ha generado sin avisos.
- Si hubo algún error, cuál es y si está resuelto.

No pegues datos de salud ni de peso en el mensaje; basta con los números de actividades.

## No hacer

- No ejecutes los scripts de `scripts/entrenamientos/` ni de `scripts/material/` como parte de esta tarea. Escriben en Garmin.
- No borres `data/` ni `.garmin_tokens`.
- No hagas commit ni push: el usuario debe pedirlo.
