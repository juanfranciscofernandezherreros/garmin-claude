# Investigación: La política de Git se cumple sola

## 1. Hooks de Git

- **Decisión**: `.githooks/` versionado y `git config core.hooksPath .githooks` (configuración local del repositorio, común a la carpeta principal y a todas sus copias de trabajo). Tres scripts `sh`:
  - `pre-commit`: la rama activa (`git symbolic-ref --short HEAD`) debe cumplir la expresión de rama; sin rama (HEAD suelto) o en `main`, `master` o `claude/…`, rechaza.
  - `commit-msg`: la primera línea debe cumplir la expresión de mensaje; si la rama lleva número, el ámbito `(NNNN)` es obligatorio y debe ser el mismo; en `fix/errata-…`, sin ámbito. Se admiten los mensajes `Merge …` que genera Git al traer `main` a la rama.
  - `pre-push`: lee las referencias de la entrada y rechaza `refs/heads/main` y `refs/heads/master` como destino; ramas y etiquetas pasan.
- **Por qué**: actúan para cualquiera que haga commits (Claude o el usuario) y viajan con el repositorio. `sh` porque Git para Windows lo trae y las copias de trabajo no tienen `.venv`.
- **Alternativas descartadas**: hooks en `.git/hooks/` (no se versionan); `pre-commit` (framework) (dependencia nueva).

## 2. Expresiones (un solo sitio)

- Rama: `^(feature|fix|hotfix|refactor|docs|chore)/[0-9]{4}-[a-z0-9][a-z0-9-]*$` o `^fix/errata-[a-z0-9][a-z0-9-]*$`.
- Mensaje: `^(feat|fix|docs|refactor|chore|test|style|perf)(\([0-9]{4}\))?!?: .+`.
- Se escriben en `git.md` y los tres consumidores (hooks de Git, hook de Claude Code y `comprobar.py git`) las copian tal cual; `comprobar.py git` comprueba que los hooks contienen las mismas que él, para que no se separen.

## 3. Hook de Claude Code

- **Decisión**: `PreToolUse` con `matcher` `Edit|Write|NotebookEdit` en `.claude/settings.json` (del proyecto, versionado), que ejecuta `.claude/hooks/rama-del-cambio.sh`. El script lee la entrada JSON, saca `file_path` (o `notebook_path`), busca la carpeta existente más cercana y, si está en un checkout de este repositorio (`git rev-parse --git-common-dir` igual al del proyecto) y el fichero no está ignorado por git, exige que la rama de ese checkout sea de cambio. Si no, sale con código 2 y el motivo en español (Claude Code bloquea la herramienta y le enseña el motivo).
- **Por qué**: obliga a crear la rama antes del primer fichero (`git.md`), que los hooks de Git solo ven al hacer commit.
- **Límites**: no ve las escrituras desde la consola; las frena el `pre-commit`.

## 4. `comprobar.py git`

- **Decisión**: función `git(raiz=None)` y modo `git`; `specs()` la llama junto a `reglas()` y `docs()`. Errores:
  1. `core.hooksPath` distinto de `.githooks` o falta algún hook en la raíz.
  2. Las expresiones de los hooks no son las de `comprobar.py`.
  3. Rama activa que no es `main` ni de cambio y tiene commits sobre `origin/main`.
  4. Algún commit de `origin/main..HEAD` (sin merges) con un mensaje que no cumple, o con un número distinto del de la rama.
  5. Algún merge de primer nivel de `main` desde el commit de `v2026.12.06-1` sin etiqueta `vAAAA.MM.DD-N` que apunte a él.
- Usa `origin/main` si existe y, si no, `main`. Acepta `raiz` para probarlo en repositorios temporales.
- **Resuelve**: 0078/P1.

## 5. Extensión `git` de Spec Kit

- **Decisión**: `specify extension add git` en el repositorio. Probado en una copia temporal: instala `.specify/extensions/git/` (scripts y configuración), `.specify/extensions.yml` (hooks `before_specify` → `speckit.git.feature`, obligatorio; `before_constitution` → `initialize`; `commit` opcional antes y después de cada comando), `.specify/extensions/.registry` y 5 skills en `.claude/skills/speckit-git-*`.
  - **Nombre de la rama**: la extensión numera `{number}-{slug}` sin prefijo; con `GIT_BRANCH_NAME` usa el nombre exacto. `git.md` manda pasar siempre `GIT_BRANCH_NAME=<prefijo>/<NNNN>-<nombre>`, y el `pre-commit` rechaza cualquier otra.
  - **Base**: crea la rama desde `HEAD` (`git checkout -b`). `git.md` manda `git fetch origin` y `git switch --detach origin/main` antes de `/speckit-specify`.
  - **Commits automáticos**: en `git-config.yml`, `commit_style: conventional` y `auto_commit` activo en `after_specify`, `after_plan`, `after_tasks` y `after_implement`; el `commit-msg` exige el formato.
  - **Skills**: los 5 `speckit-git-*` se mueven a `~/.claude/skills/`, con los demás `/speckit-*` del usuario (spec 0076); el proyecto sigue con un solo skill propio.
  - **Caché**: `.specify/extensions/.cache/` a `.gitignore`.
- **Resuelve**: 0076/B2 (estaba `descartado`; pasa a `hecho (spec 0080, Tnnn)`).

## 6. Activación

- Al integrar, en la carpeta principal: `git config core.hooksPath .githooks` (autorizado por el usuario). Las copias de trabajo nuevas lo heredan; las antiguas sin `.githooks/` no comprueban hasta que se cree su rama desde `main` (y `comprobar.py git` lo avisa).
