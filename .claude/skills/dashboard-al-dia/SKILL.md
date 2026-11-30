---
name: dashboard-al-dia
description: Deja el dashboard al día y abierto en el ordenador, trayendo el código de main, sincronizando Garmin con Supabase, regenerando y comprobando. Úsalo cuando el usuario pida actualizar, sincronizar, refrescar, regenerar o abrir el dashboard.
---

# Dashboard al día

Todo se ejecuta desde la carpeta del proyecto (`C:\Develop\garmin-claude`). Hace falta internet y `SUPABASE_DB_URL` en `.env`. No hace falta Docker y **no se compilan las apps**.

Si el usuario pide **solo regenerar**, salta el paso 2.

## 1. Traer el código

```powershell
git status -sb
git pull --ff-only
```

Si `git pull` falla o hay ficheros modificados que lo impiden, **no uses `stash`, `reset` ni `checkout` por tu cuenta**: enseña el error, di qué ficheros están cambiados y pregunta. Puedes seguir con el paso 2 usando el código que hay, avisando de que no es el último.

## 2. Sincronizar Garmin

```powershell
.\.venv\Scripts\python.exe garmin_sync.py
.\.venv\Scripts\python.exe garmin_details.py
```

Guarda directamente en Supabase, sin duplicar: desde el último día guardado hasta hoy (mínimo 7 días; la primera vez, 90). Además rellena los datos diarios que falten en los últimos 90 días, actualiza las actividades de los últimos 30 que hayan cambiado, vuelve a bajar enteras las de los últimos 7 (spec 0069) y completa los detalles incompletos (spec 0051). Si avisa de actividades que ya no están en Garmin, díselo al usuario: **no uses `--borrar-eliminadas` sin que lo confirme**. Para un rango concreto: `garmin_sync.py --since AAAA-MM-DD`. Revisa los errores al final de `sync.log` (`Get-Content sync.log -Tail 20`). Un `WARNING` suelto es normal. Si faltan los tokens o han caducado, pide al usuario que ejecute `garmin_login.py` él mismo: no pidas su contraseña.

## 3. Generar y comprobar

Con `notas_local.py` abierto, el dashboard ya muestra lo último de Supabase al recargar (spec 0049). La generación sigue haciendo falta para la copia estática, las apps y las comprobaciones.

```powershell
.\.venv\Scripts\python.exe build_dashboard.py
```

La salida debe incluir `dashboard.html generado`, `dashboard: OK` y `navegador: OK` (pestañas en escritorio, móvil y tema oscuro). Si aparece «Aviso: no se pudo generar el resumen del entrenador» o algún error, enséñalo y no lo des por terminado. Si no se puede leer Supabase, se para y el dashboard anterior se conserva.

## 4. Abrirlo

Las notas solo funcionan si lo sirve el programa local, en `http://127.0.0.1:5182`.

```powershell
if (-not (Get-NetTCPConnection -LocalPort 5182 -State Listen -ErrorAction SilentlyContinue)) { Start-Process ".\Abrir dashboard.bat" }
```

Si ya estaba abierto, basta con recargar la página: lee Supabase de nuevo si algo ha cambiado (o con «Volver a leer» al pie). El usuario también puede sincronizar él mismo con el botón azul flotante «Sincronizar con Garmin», abajo a la derecha (spec 0058), que hace el paso 2 y vuelve a leer. Si el paso 1 trajo cambios en el código (`notas_local.py`, `datos_dashboard.py`, `build_dashboard.py` o `ui/`), pide al usuario que cierre la ventana negra y vuelve a abrirlo.

## Qué decir al usuario

- Si se ha traído código nuevo.
- Desde qué día se ha sincronizado y si hay actividades nuevas, actualizadas o que ya no están en Garmin, y huecos rellenados.
- Si hoy hay alguna actividad registrada.
- Si el dashboard se ha generado sin avisos y dónde abrirlo.
- Si algo ha fallado, qué es.

No pegues en el chat datos de salud ni de peso.

## No hacer

- No ejecutes `scripts/entrenamientos/` ni `scripts/material/`: escriben en Garmin.
- No borres `data/` ni `.garmin_tokens`.
- No muestres el contenido de `.env`.
- No hagas commit ni push sin que el usuario lo pida.
