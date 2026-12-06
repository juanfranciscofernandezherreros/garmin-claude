# Plan de implementación: La política de Git se cumple sola

**Carpeta**: `specs/0080-git-obligatorio/` | **Fecha**: 2026-12-06 | **Spec**: [spec.md](spec.md) | **Rama**: `feature/0080-git-obligatorio`

## Resumen

Cuatro capas, de la más temprana a la más tardía: (1) la extensión `git` de Spec Kit crea la rama al empezar la spec; (2) un hook de Claude Code impide editar ficheros del proyecto fuera de una rama de cambio; (3) los hooks de Git rechazan commits y pushes que incumplen la política; (4) `comprobar.py git` revisa después lo que se haya escapado y que cada paso a `main` tenga etiqueta. Las tres primeras se saltan solo a propósito (`--no-verify`, consola), y la cuarta lo detecta.

## Contexto técnico (Technical Context)

**Lenguaje/versión**: `sh` de Git para Windows (hooks de Git y de Claude Code), Python del `.venv` (`comprobar.py`), Spec Kit 1.4.6 con la extensión `git` 1.0.10

**Dependencias principales**: ninguna nueva fuera de la extensión de Spec Kit (del catálogo oficial, `spec-kit-core`)

**Almacenamiento**: N/A

**Pruebas**: repositorios temporales en la carpeta de trabajo de la sesión ([quickstart.md](quickstart.md)); `comprobar.py specs`; generación sin sincronizar

**Plataforma**: Windows 11 (Git Bash para los hooks)

**Restricciones**: los hooks de Git no pueden usar el `.venv` (las copias de trabajo no lo tienen) → `sh`; el hook de Claude Code no debe bloquear ficheros fuera del proyecto ni ignorados por git; no cambia el dashboard

## Comprobación de la constitución (Constitution Check)

| Principio | Antes | Después del diseño |
|---|---|---|
| I. La media manda | No aplica: proceso | Igual |
| II. Privacidad | Cumple: los hooks solo leen nombres de rama y mensajes | Cumple |
| III. Decide el usuario | Cumple: spec aprobada; la activación de `core.hooksPath` la autorizó el usuario; push y merge siguen con «pásalo» | Cumple; el proyecto sigue con un solo skill propio (los `speckit-git-*`, con los del usuario) |
| IV. En español | Cumple: mensajes de rechazo en español | Cumple |
| V. Un solo sitio para cada dato | Cumple: el formato de rama y mensaje vive en `git.md`; hooks y comprobación usan las mismas expresiones (decisión 2) | Cumple |
| VI. Una interfaz | No aplica | Igual |
| VII. Verificado y documentado | Cumple: pruebas con repositorios temporales | Cumple |
| VIII. Git | Es lo que se automatiza | Cumple; la constitución sube a 2.1.0 (VIII ampliado) |

## Estructura

```text
.githooks/pre-commit, commit-msg, pre-push   # NUEVOS (sh): rama, mensaje y push a main
.claude/hooks/rama-del-cambio.sh             # NUEVO (sh): hook PreToolUse de Claude Code
.claude/settings.json                        # NUEVO: registra el hook (Edit|Write|NotebookEdit)
comprobar.py                                 # git(): modo nuevo, también dentro de specs()
.specify/extensions/git/, .specify/extensions.yml, .specify/extensions/.registry   # extensión de Spec Kit
.specify/extensions/git/git-config.yml       # auto_commit tras specify, plan, tasks e implement; commit_style conventional
.gitignore                                   # .specify/extensions/.cache/
.claude/rules/git.md, pasar-a-main.md, sdd.md, .specify/memory/constitution.md (2.1.0), CLAUDE.md, README.md, specs/README.md
ARQUITECTURA.md, docs/fuente/*, CHANGELOG.md, docs/criterios.md
specs/0076-incorporar-spec-kit/backlog.md (B2 → hecho), specs/0078-politica-git/spec.md (P1 → hecho)
```

**Decisión de estructura**: hooks de Git en `sh` y versionados (`core.hooksPath`), para que cada rama lleve los suyos; el hook de Claude Code también en `sh` por la misma razón (las copias de trabajo no tienen `.venv`).
