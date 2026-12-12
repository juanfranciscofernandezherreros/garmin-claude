# Control de versiones con Git

**Excepción aprobada, solo 0096:** consultar la sección «Excepción temporal aprobada: programa 0096» de la constitución y `specs/0096-auditoria-rendimiento/planificacion-futura/DECISIONES-DEFINITIVAS.md`. En esa rama se amplía la spec activa y se ejecuta A–N sin crear nuevas ramas ni pedir otra vez las aprobaciones. Pruebas de aceptación agrupadas al final de todas las implementaciones; no se aplazan hooks, seguridad, diagnósticos previos imprescindibles, validaciones focalizadas necesarias ni auditorías obligatorias. Commits locales y registro de decisiones; corrección autónoma dentro de alcance, objetivos de rendimiento no alcanzados se registran, nuevos defectos fuera de alcance al backlog. No se relajan privacidad, equivalencia, verificación ni puerta de auditoría. No push de implementación ni merge sin permiso específico. Las instrucciones ordinarias de abajo se aplican salvo esta excepción expresa, que caduca al cerrar 0096.


Se aplica siempre (spec 0078), a **todo** cambio de ficheros del proyecto, sea del tamaño que sea. La constitución la resume en su principio VIII; el detalle está aquí. El paso final a `main` sigue la regla `pasar-a-main.md`.

## Antes de tocar nada

1. `git status` y `git branch --show-current`: enseñar la rama activa y si hay cambios pendientes.
2. Si hay cambios pendientes que **no son de la tarea**, decirlo y esperar a que el usuario diga qué hacer. No se mezclan, no se guardan aparte y no se descartan por cuenta propia.
3. Rama base: `main`, actualizada con `git fetch origin`.
4. Crear la **rama del cambio antes del primer fichero**. Nunca se trabaja sobre `main` ni sobre la rama de otro cambio.

## La rama

- Una por cambio, desde `origin/main`: `<prefijo>/<NNNN>-<nombre>`, con el número y el nombre de la carpeta de su spec (por ejemplo, `docs/0078-politica-git`).
- Prefijos: `feature/` (funcionalidad nueva), `fix/` (corrección), `hotfix/` (corrección urgente), `refactor/` (refactorización), `docs/` (documentación y proceso), `chore/` (mantenimiento).
- Sin spec (una errata de una línea): `fix/errata-<nombre>`.
- En una copia de trabajo de la sesión (rama `claude/…`), la rama del cambio se crea dentro de ella:

  ```powershell
  git fetch origin
  git switch -c docs/0078-politica-git origin/main
  git branch --unset-upstream
  ```

  Sin seguimiento de `main`, un `git push` sin argumentos nunca apunta a `main`. La primera subida, con `git push -u origin <rama>`.
- Un cambio por rama: si aparece otro, va en otra rama (y en otra spec), salvo la ampliación aprobada de alcance de 0096, que se trata como un único cambio.
- Los apuntes de peso y los cambios del plan dictados en el chat se guardan en la base local, no en ficheros: no necesitan rama. Si tocan ficheros, sí.
- Con spec, la rama la crea la extensión `git` de Spec Kit al empezar `/speckit-specify` (spec 0080): no se crea otra. Antes, desde `origin/main` y con el nombre exacto:

  ```powershell
  git fetch origin
  git switch --detach origin/main
  $env:GIT_BRANCH_NAME = "docs/0081-nombre"   # después, /speckit-specify
  ```

  Tras crearla, `git branch --unset-upstream` si sigue a `main`. Las erratas sin spec, a mano como arriba.

## Commits

- Durante la implementación, **commits pequeños y coherentes** en la rama del cambio, sin pedirlos: al terminar una fase o una tarea verificada. También tras specify, plan y tasks: Spec Kit ya no los hace solo (spec 0082).
- Formato **Conventional Commits**, con el tipo en inglés y la descripción en español: `tipo(NNNN): descripción`. Tipos: `feat`, `fix`, `docs`, `refactor`, `chore`, `test`, `style`, `perf`. El ámbito es el número de la spec (sin spec, se omite). Cuerpo opcional en español y la línea `Co-Authored-By` que indique el sistema.
- Ficheros **uno a uno**, nunca `git add .`. Nunca `.env`, `.garmin_tokens`, `dashboard.html`, logs ni datos; nada de datos de salud en los mensajes (regla `privacidad.md`).
- El historial no se reescribe: los commits antiguos se quedan como están.

## Expresiones

Las usan, tal cual, los hooks de `.githooks/`, el bloqueo de Claude Code (`.claude/hooks/rama-del-cambio.sh`) y `comprobar.py git`, que avisa si dejan de coincidir (spec 0080):

- Rama de cambio: `^(feature|fix|hotfix|refactor|docs|chore)/[0-9]{4}-[a-z0-9][a-z0-9-]*$` o, para una errata, `^fix/errata-[a-z0-9][a-z0-9-]*$`.
- Primera línea del mensaje: `^(feat|fix|docs|refactor|chore|test|style|perf)(\([0-9]{4}\))?!?: .+`. Con número en la rama, el ámbito `(NNNN)` es obligatorio y es el mismo; en una errata, sin ámbito. Se admiten los `Merge …` que genera Git.

**Nunca** `--no-verify` (ni otra forma de saltarse los hooks) sin autorización expresa del usuario para ese caso.

## Cómo se hace cumplir (spec 0080)

Cuatro capas, de la más temprana a la más tardía:

1. **Spec Kit** (`.specify/extensions/git/`): crea la rama al empezar la spec. Sus commits automáticos están **desactivados** en `git-config.yml` desde la spec 0082, porque sus scripts hacen `git add .`: los commits los hace el agente, fichero a fichero.
2. **Claude Code** (`.claude/hooks/rama-del-cambio.sh`, registrado en `.claude/settings.json`): no deja editar un fichero del proyecto no ignorado por git fuera de una rama de cambio.
3. **Git** (`.githooks/`, activo con `git config core.hooksPath .githooks`): `pre-commit` rechaza commits fuera de una rama de cambio, `commit-msg` los mensajes mal escritos y `pre-push` cualquier subida a `main`.
4. **`comprobar.py git`** (también dentro de `comprobar.py specs`): avisa si los hooks no están activos o no usan las mismas expresiones, si la rama o sus commits incumplen y si un paso a `main` no tiene etiqueta.

Si un hook rechaza algo, se corrige lo que dice (crear la rama, reescribir el mensaje); no se salta.

## Antes de integrar

1. Las comprobaciones y pruebas que toquen, en OK (`comprobar.py`, generación sin sincronizar).
2. Enseñar al usuario los ficheros modificados (`git diff --stat origin/main...`), los commits de la rama (`git log --oneline origin/main..`) y el resultado de las comprobaciones.
3. Pedir autorización. **«Pásalo»** (o equivalente) autoriza el push, la PR, el merge y la etiqueta **de ese cambio**; no hay permiso general.

Sin esa autorización no hay push, PR, merge, etiqueta ni despliegue (pasar a `main`, regenerar el dashboard del usuario, compilar o instalar las apps).

## Etiquetas

- Cada paso a `main` es una versión publicada. Tras el merge, en la carpeta principal y después del `git pull --ff-only`, una etiqueta anotada sobre el commit de merge:

  ```powershell
  git tag -a v2026.12.06-1 -m "Política de Git en la constitución (spec 0078)"
  git push origin v2026.12.06-1
  ```

- Formato `vAAAA.MM.DD-N`: la fecha del merge y N desde 1, el siguiente a las etiquetas que ya haya de ese día (`git tag --list "vAAAA.MM.DD-*"`).

## Comandos destructivos

Ninguno sin autorización expresa del usuario **para ese caso**:

- `git reset --hard`, `git clean`, `git checkout --` o `git restore` sobre cambios que no son de la tarea.
- `git push --force` (también `--force-with-lease`), `git rebase` o `git commit --amend` de commits ya subidos.
- `git branch -D`, borrar ramas remotas o etiquetas.
- `git stash` sin una etiqueta única (la pila es común a todas las copias de trabajo).

Si algo falla (conflicto, `git pull --ff-only` que no avanza, una comprobación en rojo), **se para** y se dice qué ha pasado. Los cambios del usuario no se sobrescriben ni se borran.

## Flujo de cada petición

1. Analizar el estado del repositorio.
2. Identificar la rama base (`main`).
3. Crear la rama del cambio.
4. Spec con Spec Kit (`/speckit-specify`).
5. Plan técnico (`/speckit-plan`).
6. Tareas (`/speckit-tasks`).
7. Análisis de coherencia (`/speckit-analyze`).
8. Implementación.
9. Commits durante el desarrollo.
10. Pruebas y comprobaciones.
11. Resumen de los cambios: ficheros, commits y pruebas.
12. Petición de autorización.
13. Integración, solo con ella (`pasar-a-main.md`).

Las aprobaciones de la spec y del plan (regla `sdd.md`) siguen igual: van entre los pasos 4 y 5 y entre los 5 y 6.
