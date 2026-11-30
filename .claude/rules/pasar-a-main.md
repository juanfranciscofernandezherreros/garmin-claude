# Pasar un cambio a main («pásalo»)

Se aplica siempre (spec 0071). Cuando el usuario diga **«pásalo»** (o algo equivalente: «súbelo», «ponlo en mi dashboard») sobre un cambio terminado, se hace **siempre igual**. Para el usuario, un cambio no está hecho hasta que lo ve en su dashboard.

## Pasos

1. `git status` y añadir los ficheros **uno a uno** (nunca `git add .`). Nunca `.env`, `.garmin_tokens`, `dashboard.html`, logs ni datos (regla `privacidad.md`).
2. Commit en español que describa el cambio, con la línea `Co-Authored-By` que indique el sistema, y subida de la rama.
3. PR contra `main` y mezclarla.
4. En la carpeta principal, `C:\Develop\garmin-claude`: `git pull --ff-only` y `.\.venv\Scripts\python.exe build_dashboard.py`, **sin sincronizar**, con todo en OK.
5. Si el cambio toca código (`notas_local.py`, `datos_dashboard.py`, `build_dashboard.py`, `coach.py`, `ui/` o los scripts de sincronización), reiniciar el programa del dashboard: cerrar `notas_local.py` y abrir `Abrir dashboard.bat`. Comprobar que `http://127.0.0.1:5182` sirve lo nuevo.
6. Decir en una frase que **ya está en su dashboard**, con el enlace a la PR y si hay que recargar la página. Sin hablar de «worktree».

## Antes de pasarlo

- Si el cambio toca la **sincronización** (`garmin_sync.py`, `garmin_details.py`, `datos_bd.py`), no se sincroniza desde el dashboard ni desde la carpeta principal hasta que esté en main: el código antiguo guardaría los datos a su manera. Avisar al usuario de esto mientras no esté pasado.
- La spec del cambio tiene que estar cerrada y documentada (regla `sdd.md`).

## Límites

- Solo con el «pásalo» del usuario **para ese cambio**: no hay permiso general para subir (CLAUDE.md).
- No compila ni instala las apps del móvil; eso se pide aparte.
- Si algo falla (conflicto, `git pull` que no avanza, una comprobación en rojo), **se para** y se dice qué ha pasado. Sin `stash`, `reset` ni `checkout` por cuenta propia.
