# Investigación: Política de Git en la constitución

## 1. Dónde vive la política

- **Decisión**: una regla nueva, `.claude/rules/git.md`, sin `paths:` (se aplica siempre), con la política completa. La constitución la resume en el principio VIII y `CLAUDE.md` la lista en su tabla.
- **Por qué**: la constitución dice que mandan `CLAUDE.md` y las reglas; si la política solo estuviera en la constitución, el «no hagas commit» de `CLAUDE.md` seguiría ganando. Un solo sitio con el detalle (principio V) y resúmenes que lo citan.
- **Alternativas descartadas**: ampliar `pasar-a-main.md` (solo cubre el final del cambio, y la rama hay que crearla al principio); escribirlo todo en `CLAUDE.md` (lo alarga y repite lo que ya tienen las reglas).

## 2. Sitios que hoy contradicen la política

Búsqueda de «commit», «push», «rama» y «etiqueta» en el proceso:

| Fichero | Hoy dice | Pasa a decir |
|---|---|---|
| `CLAUDE.md` («Commits y GitHub») | No hagas commit ni push sin que el usuario lo pida; mensajes en español | Commits en la rama del cambio sí; push, PR, merge y etiquetas con autorización; Conventional Commits en español; regla `git.md` |
| `.specify/memory/constitution.md` (III) | Nada de commit ni push sin que el usuario lo pida | Remite al VIII |
| `.claude/rules/pasar-a-main.md` (paso 2) | Commit en español | Commit de lo que quede con Conventional Commits; resumen previo; etiqueta tras el merge |
| `.claude/skills/dashboard-al-dia/SKILL.md` | No hagas commit ni push sin que el usuario lo pida | El skill no hace commits; push y merge, solo con autorización (`git.md`) |
| `.specify/templates/overrides/tasks-template.md` | Nada de commit ni push sin que lo pida el usuario | Commits en la rama del cambio; integrar, con «pásalo» (`git.md`, `pasar-a-main.md`) |

`sdd.md` no lo contradice, pero no dice cuándo se crea la rama: se añade el paso 0. `privacidad.md`, `peso.md` y `python.md` hablan de qué **no** va en los commits: siguen igual.

## 3. Nombre de la rama

- **Decisión**: `<prefijo>/<NNNN>-<nombre-corto>`, con el número y el nombre de la carpeta de la spec. Prefijos: `feature/`, `fix/`, `hotfix/`, `refactor/`, `docs/`, `chore/`. Sin spec (errata): `fix/errata-<nombre>`.
- **Por qué**: decisión del usuario; el número enlaza la rama con su spec y con la PR. `create-new-feature.ps1` no crea ramas (la extensión `git` no está instalada), así que no hay duplicados.
- **Cómo se crea en una copia de trabajo**: `git fetch origin` y `git switch -c <rama> origin/main`, seguido de `git branch --unset-upstream` para que un `git push` sin argumentos nunca apunte a `main`. La primera subida, con `git push -u origin <rama>`.

## 4. Mensajes de commit

- **Decisión**: Conventional Commits con tipo estándar y descripción en español: `tipo(NNNN): descripción`. Tipos: `feat`, `fix`, `docs`, `refactor`, `chore`, `test`, `style`, `perf`. El ámbito es el número de spec (o se omite sin spec). Cuerpo opcional en español y la línea `Co-Authored-By` que indique el sistema.
- **Por qué**: decisión del usuario; mantiene el español de `CLAUDE.md` y la compatibilidad con las herramientas de Conventional Commits.
- **Historial**: los commits antiguos no se reescriben.

## 5. Etiquetas

- **Decisión**: tras cada merge en `main` (el «pásalo»), en la carpeta principal y después del `git pull --ff-only`: `git tag -a vAAAA.MM.DD-N -m "<título del cambio>"` sobre el commit de merge y `git push origin vAAAA.MM.DD-N`. N empieza en 1 cada día y se calcula con las etiquetas que ya existan de esa fecha.
- **Por qué**: decisión del usuario («cada paso a main»); con fecha porque el proyecto no tiene versiones semánticas de la aplicación, y anotadas para que lleven el título.
- **Alternativa descartada**: versión semántica (`v1.2.3`): no hay API pública que versionar y obligaría a decidir mayor/menor en cada cambio.

## 6. Comandos destructivos

- **Decisión**: la regla los lista: `git reset --hard`, `git push --force` (y `--force-with-lease`), `git rebase` de ramas subidas, `git clean`, `git checkout --`/`git restore` sobre cambios que no son de la tarea, `git stash` sin etiqueta única, `git branch -D`, borrar etiquetas o ramas remotas, y `git commit --amend` de commits subidos. Ninguno sin autorización expresa del usuario para ese caso.
- **Por qué**: protegen el historial y los cambios del usuario (reglas 1, 14 y 16). `pasar-a-main.md` ya prohibía `stash`, `reset` y `checkout` por cuenta propia: se mantiene y cita la lista.

## 7. Autorización y resumen

- **Decisión**: antes de pedir autorización, Claude enseña los ficheros modificados (`git diff --stat main...`), los commits de la rama (`git log --oneline main..`) y el resultado de las comprobaciones. «Pásalo» (o equivalente) autoriza push, PR, merge y etiqueta **de ese cambio**.
- **Por qué**: reglas 11, 12 y 13; ya era así para el merge (`pasar-a-main.md`), ahora con el resumen fijo y la etiqueta.
