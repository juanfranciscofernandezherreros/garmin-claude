# Pasar un cambio a main («pásalo»)

Se aplica siempre (spec 0071). Cuando el usuario diga **«pásalo»** (o algo equivalente: «súbelo», «ponlo en mi dashboard») sobre un cambio terminado, se hace **siempre igual**. Para el usuario, un cambio no está hecho hasta que lo ve en su dashboard.

## Pasos

0. Antes del «pásalo», ya enseñados al usuario: ficheros modificados, commits de la rama y resultado de las comprobaciones (regla `git.md`).
1. `git status` y añadir lo que quede **uno a uno** (nunca `git add .`). Nunca `.env`, `.garmin_tokens`, `dashboard.html`, logs ni datos (regla `privacidad.md`).
2. Commit de lo que quede con Conventional Commits (`tipo(NNNN): descripción en español`), con la línea `Co-Authored-By` que indique el sistema, y subida de la rama del cambio (`git push -u origin <rama>`).
3. PR contra `main` y mezclarla.
4. En la carpeta principal, `C:\Develop\garmin-claude`: `git pull --ff-only` y `.\.venv\Scripts\python.exe build_dashboard.py`, **sin sincronizar**, con todo en OK.
4b. Etiqueta anotada `vAAAA.MM.DD-N` sobre el merge y su subida (`git push origin <etiqueta>`), según `git.md`.
4c. `.\.venv\Scripts\python.exe comprobar.py git` en la carpeta principal, en OK: hooks activos (`core.hooksPath` = `.githooks`; si no, `git config core.hooksPath .githooks`) y el merge con su etiqueta (spec 0080).
5. Si el cambio toca código (`notas_local.py`, `datos_dashboard.py`, `build_dashboard.py`, `coach.py`, `ui/`, `frontend/`, `backend/` o los scripts de sincronización), reiniciar el programa del dashboard: cerrar `notas_local.py` y abrir `Abrir dashboard.bat`. Comprobar que `http://127.0.0.1:5182` sirve lo nuevo.
6. Decir en una frase que **ya está en su dashboard**, con el enlace a la PR, la etiqueta y si hay que recargar la página. Sin hablar de «worktree».

## Antes de pasarlo

- Si el cambio toca la **sincronización** (`garmin_sync.py`, `garmin_details.py`, `datos_bd.py` o, desde la spec 0089, `backend/app/services/sync_service.py`, `backend/app/repositories/` y `backend/app/integrations/`), no se sincroniza desde el dashboard ni desde la carpeta principal hasta que esté en main: el código antiguo guardaría los datos a su manera. Avisar al usuario de esto mientras no esté pasado.
- La spec del cambio tiene que estar cerrada y documentada (regla `sdd.md`).

## Límites

- Solo con el «pásalo» del usuario **para ese cambio**: no hay permiso general para subir (regla `git.md`).
- No compila ni instala las apps del móvil; eso se pide aparte.
- Si algo falla (conflicto, `git pull` que no avanza, una comprobación en rojo), **se para** y se dice qué ha pasado. Sin `stash`, `reset`, `checkout` ni ningún otro comando destructivo de la lista de `git.md` por cuenta propia.
