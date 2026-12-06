# Plan de implementación: Política de Git en la constitución

**Carpeta**: `specs/0078-politica-git/` | **Fecha**: 2026-12-06 | **Spec**: [spec.md](spec.md) | **Rama**: `docs/0078-politica-git`

**Entrada**: la especificación `specs/0078-politica-git/spec.md`

**Nota**: la rellena `/speckit-plan`. Todo en español; los nombres de ficheros, funciones y variables, como están en el código.

## Resumen

La política de Git se escribe **una vez**, en una regla nueva que se aplica siempre (`.claude/rules/git.md`), y la constitución la resume en un principio VIII. Como la constitución dice que mandan `CLAUDE.md` y las reglas, también se cambian los cinco sitios que hoy dicen «nada de commit ni push sin que lo pida el usuario» o describen el paso a `main` sin ramas, Conventional Commits ni etiquetas. No cambia ningún fichero de código: solo texto del proceso y su documentación.

## Contexto técnico (Technical Context)

**Lenguaje/versión**: Markdown y JSON (documentación); Python del `.venv` solo para `comprobar.py` y `docs/generar.py`

**Dependencias principales**: ninguna nueva; Git y `gh`, que ya se usan

**Almacenamiento**: N/A (no toca Supabase ni datos)

**Pruebas**: `comprobar.py specs` (con `reglas` y `docs`); lectura cruzada de los ficheros del proceso ([quickstart.md](quickstart.md)); `git diff` sin código; generación sin sincronizar

**Plataforma**: Windows 11 (PowerShell y Git Bash)

**Tipo de proyecto**: proceso de desarrollo (constitución, reglas, documentación)

**Objetivos de rendimiento**: N/A

**Restricciones**: no reescribir el historial; no quitar ni cambiar el sentido de los principios I–VII, salvo la frase del III sobre commits, que pasa a remitir al VIII por decisión del usuario; ningún `.py`, `.js`, `.bat`, `.kt` ni `.mc` cambia

**Alcance**: constitución, `CLAUDE.md`, reglas (`git.md` nueva, `sdd.md`, `pasar-a-main.md`), skill `dashboard-al-dia`, plantilla de tareas y su documentación

## Comprobación de la constitución (Constitution Check)

*PUERTA: debe pasar antes de la investigación (fase 0) y otra vez después del diseño (fase 1).*

| Principio | Antes | Después del diseño |
|---|---|---|
| I. La media manda | No aplica: proceso; la spec dice que no aporta directamente a la media | Igual |
| II. Privacidad | Cumple: commits y etiquetas siguen sin datos de salud; la regla nueva lo repite | Cumple |
| III. Decide el usuario | **Cambia con su aprobación**: hoy prohíbe commits sin pedirlos; el usuario decide que los commits en la rama del cambio no necesitan permiso y que push, PR, merge y etiquetas sí. La aprobación es la de la spec | Cumple: la frase del III remite al VIII y la decisión sigue siendo del usuario en todo lo que sale de su ordenador |
| IV. En español | Cumple: descripción de los commits en español; solo el tipo (`docs`, `fix`…) en inglés, por decisión del usuario | Cumple |
| V. Un solo sitio para cada dato | Cumple: la política vive en `git.md`; los demás ficheros la resumen o la citan | Cumple |
| VI. Una interfaz, todas las salidas | No aplica: no toca la interfaz | Igual |
| VII. Verificado y documentado | Cumple: comprobaciones y lectura cruzada en [quickstart.md](quickstart.md); `ARQUITECTURA.md`, `CHANGELOG.md`, criterios e ingeniería inversa en el cierre | Cumple |

Sin incumplimientos: el cambio del III es una enmienda aprobada por el usuario, que es lo que pide el gobierno de la constitución (con spec y subida de versión).

## Estructura

### Documentación (de este cambio)

```text
specs/0078-politica-git/
├── spec.md              # /speckit-specify
├── plan.md              # este fichero
├── research.md          # fase 0: decisiones
├── quickstart.md        # fase 1: cómo comprobarlo
├── checklists/
│   └── requirements.md  # calidad de la spec
└── tasks.md             # fase 2 (/speckit-tasks)
```

Sin `data-model.md` ni `contracts/`: no hay datos ni interfaces.

### Ficheros que cambian (raíz del repositorio)

```text
.claude/rules/git.md                          # NUEVA: la política completa (siempre)
.specify/memory/constitution.md               # 1.1.0: principio VIII, III remite al VIII, flujo con la rama, informe
CLAUDE.md                                     # «Commits y GitHub» y la tabla de reglas
.claude/rules/pasar-a-main.md                 # Conventional Commits, resumen antes del «pásalo», etiqueta tras el merge
.claude/rules/sdd.md                          # paso 0: la rama antes de /speckit-specify
.claude/skills/dashboard-al-dia/SKILL.md      # la frase de los commits
.specify/templates/overrides/tasks-template.md # la nota de los commits
docs/fuente/reglas.json, ARQUITECTURA.md      # la regla nueva; docs/generar.py regenera la ingeniería inversa
CHANGELOG.md, docs/criterios.md, docs/fuente/historial.json
```

**Decisión de estructura**: una regla propia (no una sección de `pasar-a-main.md`) porque la política se aplica **desde el principio** de cada cambio, no solo al pasarlo a `main`. `pasar-a-main.md` sigue siendo el «cómo» del final y cita `git.md`.
