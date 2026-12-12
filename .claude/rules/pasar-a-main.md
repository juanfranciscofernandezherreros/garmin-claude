# Pasar un cambio a main («pásalo»)

**0096:** el propietario no autoriza integrar el programa ampliado. Su PR abierta no concede permiso; publicar esta documentación no autoriza subir implementación ni merge. No ejecutar estos pasos para 0096 hasta aprobación específica, auditoría vigente y cierre verificado. La CI post-integración obligatoria, si se autoriza en el futuro, no es la batería histórica de mediciones y no queda suprimida por la política de pruebas finales.


Se aplica siempre (spec 0071). Cuando el usuario diga **«pásalo»** (o algo equivalente: «súbelo», «ponlo en mi dashboard») sobre un cambio terminado, se hace **siempre igual**. Para el usuario, un cambio no está hecho hasta que lo ve en su dashboard.

## Pasos

0. Antes del «pásalo», ya enseñados al usuario: ficheros modificados, commits de la rama y resultado de las comprobaciones (regla `git.md`).
1. `git status` y añadir lo que quede **uno a uno** (nunca `git add .`). Nunca `.env`, `.garmin_tokens`, `dashboard.html`, logs ni datos (regla `privacidad.md`).
2. Commit de lo que quede con Conventional Commits (`tipo(NNNN): descripción en español`), con la línea `Co-Authored-By` que indique el sistema, y subida de la rama del cambio (`git push -u origin <rama>`).
3. PR contra `main` y mezclarla.
4. En la carpeta principal, `C:\Develop\garmin-claude`: `git pull --ff-only` y `.\.venv\Scripts\python.exe comprobar.py ci`, con todo en OK (spec 0095: ya no se regenera ningún HTML; la web lee la base por la API).
4b. Etiqueta anotada `vAAAA.MM.DD-N` sobre el merge y su subida (`git push origin <etiqueta>`), según `git.md`.
4c. `.\.venv\Scripts\python.exe comprobar.py git` en la carpeta principal, en OK: hooks activos (`core.hooksPath` = `.githooks`; si no, `git config core.hooksPath .githooks`) y el merge con su etiqueta (spec 0080).
5. Si el cambio toca código (`ui/`, `frontend/` o `backend/`), reiniciar el programa del dashboard: cerrar la ventana del dashboard (`servidor_local.py`) y abrir `Abrir dashboard.bat`. Comprobar que `http://127.0.0.1:5180` enseña lo nuevo.
6. Decir en una frase que **ya está en su dashboard**, con el enlace a la PR, la etiqueta y si hay que recargar la página. Sin hablar de «worktree».

## Antes de pasarlo

- Si el cambio toca la **sincronización** (`backend/app/cli/garmin_sync.py`, `garmin_details.py`, `datos.py`, `backend/app/services/sync_service.py`, `backend/app/repositories/` o `backend/app/integrations/`), no se sincroniza desde el dashboard ni desde la carpeta principal hasta que esté en main: el código antiguo guardaría los datos a su manera. Avisar al usuario de esto mientras no esté pasado.
- La spec del cambio tiene que estar cerrada y documentada (regla `sdd.md`).

## Límites

- Solo con el «pásalo» del usuario **para ese cambio**: no hay permiso general para subir (regla `git.md`).
- No compila ni instala las apps del móvil; eso se pide aparte.
- Si algo falla (conflicto, `git pull` que no avanza, una comprobación en rojo), **se para** y se dice qué ha pasado. Sin `stash`, `reset`, `checkout` ni ningún otro comando destructivo de la lista de `git.md` por cuenta propia.
