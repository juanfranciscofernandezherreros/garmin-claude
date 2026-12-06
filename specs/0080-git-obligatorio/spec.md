# Especificación: La política de Git se cumple sola

**Carpeta**: `specs/0080-git-obligatorio/`

**Creada**: 2026-12-06

**Estado**: cerrada

**Petición**: «Quiero que lo hagas posible para no tener que estar pendiente ya que eso es obligatorio siempre»: que la política de Git (regla `git.md`, spec 0078) no dependa de que Claude o el usuario se acuerden, sino que se compruebe y se bloquee sola.

**Decisiones del usuario** (2026-12-06): los cuatro mecanismos propuestos —hooks de Git, bloqueo en Claude Code, comprobación en `comprobar.py` y la extensión `git` de Spec Kit— y que Claude active los hooks de Git al integrar.

**Qué aporta a la media**: nada directamente. Mantenimiento del proceso: cada cambio queda en su rama y con su historial sin depender de la memoria de nadie.

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Git rechaza lo que incumple la política (Prioridad: P1)

Quien haga un commit (Claude o el usuario) en `main`, en una rama sin el formato `<prefijo>/<NNNN>-<nombre>` o con un mensaje que no sea Conventional Commits, ve el commit rechazado con el motivo en español. Un push directo a `main` también se rechaza.

**Prueba independiente**: en un repositorio de prueba con los hooks, cada caso incumplidor se rechaza y cada caso correcto pasa.

**Escenarios de aceptación**:

1. **Dado** la rama `main` (o `claude/…`), **cuando** se intenta un commit, **entonces** se rechaza y se explica cómo crear la rama.
2. **Dado** la rama `fix/0081-algo`, **cuando** el mensaje es `arreglo del menú`, **entonces** se rechaza; con `fix(0081): arreglo del menú`, pasa; con `fix(0082): …`, se rechaza (el número no es el de la rama).
3. **Dado** un push a `main`, **cuando** se intenta, **entonces** se rechaza; el push de una rama de cambio o de una etiqueta pasa.

---

### Historia 2 - Claude no puede tocar ficheros fuera de una rama de cambio (Prioridad: P1)

Si la rama activa no es una rama de cambio, Claude Code bloquea que Claude edite o cree ficheros del proyecto, con el motivo. Así la rama se crea **antes** del primer fichero, como pide `git.md`.

**Prueba independiente**: con la rama `main` o `claude/…`, un intento de editar un fichero del proyecto se bloquea; en una rama de cambio, pasa; un fichero fuera del proyecto (memoria, temporales) no se bloquea.

**Escenarios de aceptación**:

1. **Dado** la rama `claude/…`, **cuando** Claude intenta crear o editar un fichero del proyecto, **entonces** se bloquea y se le dice que cree la rama del cambio.
2. **Dado** la rama `docs/0080-…`, **cuando** edita, **entonces** pasa.

---

### Historia 3 - La comprobación avisa de lo que se haya escapado (Prioridad: P1)

`comprobar.py git` (y `comprobar.py specs`, que lo incluye) comprueba que los hooks están activos, que la rama y los mensajes de sus commits cumplen la política y que cada paso a `main` desde la spec 0078 tiene su etiqueta.

**Prueba independiente**: en un repositorio de prueba, un commit con mensaje incorrecto, los hooks desactivados o un merge sin etiqueta dan error; todo correcto, OK.

---

### Historia 4 - Spec Kit crea la rama al empezar la spec (Prioridad: P2)

Al ejecutar `/speckit-specify`, la extensión `git` de Spec Kit crea la rama del cambio desde `main` con el nombre de la política (`<prefijo>/<NNNN>-<nombre>`), y hace commit al terminar la spec, el plan, las tareas y la implementación con mensajes Conventional Commits.

**Prueba independiente**: en una copia temporal con la extensión, `/speckit-specify` con el nombre de rama crea la rama esperada y la carpeta de la spec con el mismo número.

### Casos límite

- `git commit --no-verify` se salta los hooks de Git: la regla lo prohíbe sin autorización y `comprobar.py git` lo detecta después por los mensajes.
- Las ediciones con la consola (no con las herramientas de edición) no las ve el bloqueo de Claude Code; las frena el hook de commit.
- Copias de trabajo antiguas creadas antes de este cambio no tienen `.githooks/`: Git no encuentra los hooks y no comprueba; `comprobar.py git` avisa si faltan.
- En la carpeta principal, sobre `main`, no se hacen commits: solo `git pull --ff-only` y etiquetas, que los hooks no bloquean.
- Los apuntes de peso y los cambios del plan dictados no tocan ficheros del proyecto: no los bloquea nada.
- Las erratas sin spec van en `fix/errata-<nombre>` con `fix: …` (sin número).

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: Hooks de Git versionados en `.githooks/`: `pre-commit` rechaza commits fuera de una rama `<prefijo>/<NNNN>-<nombre>` o `fix/errata-<nombre>`; `commit-msg` exige `tipo(NNNN): descripción` (o `tipo: descripción` en las erratas) con el número de la rama; `pre-push` rechaza subir a `main` o `master`. Mensajes en español.
- **FR-002**: `core.hooksPath` apunta a `.githooks` en el repositorio; Claude lo activa al integrar este cambio.
- **FR-003**: Un hook de Claude Code (`PreToolUse` de las herramientas de edición) DEBE bloquear la creación o edición de ficheros del proyecto si la rama activa no es una rama de cambio, y dejar pasar los ficheros de fuera del proyecto.
- **FR-004**: `comprobar.py git`, incluido en `comprobar.py specs`, DEBE dar error si: los hooks no están activos; la rama activa no es `main` ni una rama de cambio y tiene commits propios; algún commit de la rama no cumple el formato; algún merge en `main` desde la etiqueta `v2026.12.06-1` no tiene etiqueta. Resuelve 0078/P1.
- **FR-005**: La extensión `git` de Spec Kit DEBE quedar instalada y configurada para crear la rama con el nombre exacto de la política (`GIT_BRANCH_NAME`) desde `origin/main` y hacer commits Conventional Commits tras specify, plan, tasks e implement. Resuelve 0076/B2.
- **FR-006**: `git.md`, `pasar-a-main.md`, la constitución (VIII) y `CLAUDE.md` DEBEN contar los mecanismos y prohibir `--no-verify` sin autorización.
- **FR-007**: El cambio NO DEBE cambiar el comportamiento del dashboard, de las apps ni de la sincronización.

## Criterios de éxito *(obligatorio)*

- **SC-001**: En un repositorio de prueba, los hooks de Git rechazan los 5 casos incumplidores (commit en `main`, en `claude/…`, mensaje sin formato, número distinto, push a `main`) y dejan pasar los 3 correctos (commit en rama de cambio, errata, push de rama o etiqueta).
- **SC-002**: El hook de Claude Code bloquea una edición en una rama que no es de cambio y deja pasar una en rama de cambio y otra fuera del proyecto.
- **SC-003**: `comprobar.py git` da error en los 4 casos de FR-004 y OK en el repositorio real tras integrar.
- **SC-004**: Con la extensión, `/speckit-specify` crea la rama `<prefijo>/<NNNN>-<nombre>` y `specs/NNNN-<nombre>/` con el mismo número (en una copia temporal).
- **SC-005**: `comprobar.py specs` en OK y generación sin sincronizar en OK.

## Supuestos

- Los hooks de Git son scripts `sh` (Git para Windows los ejecuta con su `sh`), sin depender del `.venv`, que las copias de trabajo no tienen.
- Los skills de la extensión (`speckit-git-*`) se instalan con los demás `/speckit-*` del usuario, fuera del proyecto (como decidió la spec 0076), para que el proyecto siga con un solo skill propio.
- La extensión crea la rama desde donde esté `HEAD`: antes de `/speckit-specify` se pone `HEAD` en `origin/main` (paso que la regla fija y el hook de commit comprueba).

## Datos sensibles *(obligatorio)*

- No toca datos personales.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Protección de la rama `main` en GitHub (exige permisos de administración y depende del plan de GitHub) | Diseño de la spec 0080 | baja | pendiente |

## Registro de cambios de la spec

- 2026-12-06 — creada en la rama `feature/0080-git-obligatorio` con las decisiones del usuario (los cuatro mecanismos; Claude activa los hooks al integrar).
- 2026-12-06 — aprobada por el usuario.
- 2026-12-06 — plan aprobado por el usuario.
- 2026-12-06 — implementada en `feature/0080-git-obligatorio` con commits por fase, verificada (SC-001 a SC-005) y cerrada. Resuelve 0078/P1 (T008) y 0076/B2 (T010); P1 sigue `pendiente`. Los hooks quedan activos (`core.hooksPath`, autorizado por el usuario). T018: resumen enseñado y autorización pedida; la integración y la etiqueta, con el «pásalo».
