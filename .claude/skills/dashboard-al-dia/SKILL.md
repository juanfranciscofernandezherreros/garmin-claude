---
name: dashboard-al-dia
description: Deja el dashboard al día y abierto en el ordenador, trayendo el código de main, sincronizando Garmin con la base local, regenerando y comprobando. Úsalo cuando el usuario pida actualizar, sincronizar, refrescar, regenerar o abrir el dashboard.
---

# Dashboard al día

Todos los pasos los hace `backend\app\cli\dashboard_al_dia.py` (spec 0073), en la carpeta del proyecto (`C:\Develop\garmin-claude`). Hace falta internet (para Garmin), el PostgreSQL local encendido y `GARMIN_DB_URL` en `.env`. No hace falta Docker y **no se compilan las apps**.

## Ejecutarlo

```powershell
Set-Location C:\Develop\garmin-claude
.\.venv\Scripts\python.exe backend\app\cli\dashboard_al_dia.py
```

Si el usuario pide **solo ver o regenerar** el dashboard, añade `--solo-regenerar` (no sincroniza con Garmin). Otras opciones: `--sin-pull` (no trae el código) y `--no-abrir` (no abre ni reinicia el dashboard). Ejecútalo con un tiempo de espera largo (hasta 10 minutos).

Lo que hace, en orden:

1. **Código:** `git status -sb` y `git pull --ff-only`. Si no puede avanzar, enseña el error y los ficheros cambiados y sigue con el código que hay. Nunca usa `stash`, `reset` ni `checkout`.
2. **Garmin:** `garmin_sync.py` y `garmin_details.py` de `backend/app/cli/`, sin argumentos (nunca `--borrar-eliminadas`). Guarda en la base local sin duplicar: desde el último día guardado hasta hoy (mínimo 7 días; la primera vez, 90), rellena huecos de 90 días, actualiza actividades de 30, vuelve a bajar las de 7 (spec 0069) y completa detalles (spec 0051). Enseña las líneas `ERROR` del final de `sync.log`.
3. **Generar y comprobar:** `generar_dashboard.py`. Exige `dashboard.html generado`, `dashboard: OK` y `navegador: OK`, ninguna comprobación que no esté en OK, ningún `ERROR` y ningún «Aviso: no se pudo generar el resumen del entrenador». Si no, para y no abre nada.
4. **Abrir:** si nada escucha en `http://127.0.0.1:5182`, lanza `Abrir dashboard.bat`. Si ya estaba abierto y el paso 1 trajo código del dashboard (`ui/`, `frontend/` o `backend/app/`), lo reinicia. La página está en `http://127.0.0.1:5180`.

Termina con un **Resumen** y sale con 0 si todo está en OK y con 1 si algo ha fallado.

## Qué hacer con el resultado

- **Salida 1:** enseña los fallos del resumen y no lo des por terminado.
- **Tokens:** si dice que faltan o han caducado, pide al usuario que ejecute `backend\app\cli\garmin_login.py` él mismo. No pidas su contraseña.
- **Actividades que ya no están en Garmin:** díselo al usuario. **No uses `--borrar-eliminadas` sin que lo confirme** (`garmin_sync.py --borrar-eliminadas`, aparte del script).
- **Pull que no avanza:** di qué ficheros están cambiados y pregunta qué hacer con ellos.
- Para un rango concreto, aparte: `garmin_sync.py --since AAAA-MM-DD`.

## Qué decir al usuario

- Si se ha traído código nuevo.
- Desde qué día se ha sincronizado y si hay actividades nuevas, actualizadas o que ya no están en Garmin, y huecos rellenados.
- Si el dashboard se ha generado sin avisos y dónde abrirlo. Si ya estaba abierto, que recargue la página. También puede sincronizar él mismo con el botón azul flotante «Sincronizar con Garmin», abajo a la derecha (spec 0058).
- Si algo ha fallado, qué es.

No pegues en el chat datos de salud ni de peso.

## No hacer

- No ejecutes `scripts/entrenamientos/` ni `scripts/material/`: escriben en Garmin.
- No borres `data/` ni `.garmin_tokens`.
- No muestres el contenido de `.env`.
- Este skill no hace commits ni cambia de rama. Push y merge, solo con la autorización del usuario (regla `git.md`).
