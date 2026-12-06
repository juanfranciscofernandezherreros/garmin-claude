# Plan de implementación: La comprobación de reglas no mira las copias de trabajo

**Carpeta**: `specs/0077-reglas-sin-worktrees/` | **Fecha**: 2026-12-06 | **Spec**: [spec.md](spec.md)

**Entrada**: la especificación `specs/0077-reglas-sin-worktrees/spec.md`

**Nota**: la rellena `/speckit-plan`. Todo en español; los nombres de ficheros, funciones y variables, como están en el código.

## Resumen

`comprobar.py reglas` recorre la carpeta del proyecto con `_ficheros()` y, desde la carpeta principal, entra en `.claude/worktrees/`, donde están las copias de trabajo de las sesiones de Claude. Cada `.py` de esas copias aparece como fichero del proyecto sin regla. Se deja fuera esa carpeta en `_ficheros()`, con el mismo estilo que las exclusiones que ya tiene (`.specify`, compilados de la APK y de la app nativa), y se prueba con una carpeta de proyecto temporal con una copia de trabajo falsa.

Además (FR-006), `specs()` deja de exigir `plan.md` y `tasks.md` a una spec de Spec Kit que no esté cerrada: hoy da «faltan tasks.md» entre `/speckit-plan` y `/speckit-tasks`. Al cerrarla ya los exige (`cerrada sin …`), así que basta con no comprobarlos antes.

Y (FR-007, añadido tras implementar) `docs()` decide qué specs están cerradas con `_estado_spec()`, como `specs()`: hasta ahora solo reconocía `**Estado:** cerrada` y las specs de Spec Kit no se comprobaban en el historial ni en la auditoría.

## Contexto técnico (Technical Context)

**Lenguaje/versión**: Python 3 del `.venv` (nunca el global)

**Dependencias principales**: ninguna nueva; solo la biblioteca estándar (`pathlib`)

**Almacenamiento**: N/A (no toca Supabase ni datos)

**Pruebas**: `comprobar.py reglas`, `specs` y `docs` desde la carpeta principal y desde una copia de trabajo; `reglas()` con una carpeta de proyecto temporal (ver [quickstart.md](quickstart.md)); `build_dashboard.py` sin sincronizar

**Plataforma**: Windows 11 (PowerShell y Git Bash)

**Tipo de proyecto**: comprobación del proceso (herramienta interna)

**Objetivos de rendimiento**: N/A. Recorrer las copias para descartarlas después ya pasa hoy con `.venv`; no se busca acelerar (ver [research.md](research.md))

**Restricciones**: no cambiar las demás exclusiones; no dejar de detectar un `.py` o `.bat` del proyecto sin regla

**Alcance**: `comprobar.py` (`_ficheros()`) y su documentación; ninguna pestaña ni app

## Comprobación de la constitución (Constitution Check)

*PUERTA: debe pasar antes de la investigación (fase 0) y otra vez después del diseño (fase 1).*

| Principio | Antes | Después del diseño |
|---|---|---|
| I. La media manda | No aplica: mantenimiento del proceso; la spec dice que no aporta directamente a la media | Igual |
| II. Privacidad | Cumple: no toca datos ni registra nada nuevo | Cumple |
| III. Decide el usuario | Cumple: spec aprobada; el plan espera su aprobación; sin commit sin pedirlo | Cumple |
| IV. En español | Cumple: spec, plan, mensajes y comentarios en español | Cumple |
| V. Un solo sitio para cada dato | No aplica: no toca el plan ni la interfaz | Igual |
| VI. Una interfaz, todas las salidas | No aplica: no toca el dashboard ni las apps | Igual |
| VII. Verificado y documentado | Cumple: pruebas en [quickstart.md](quickstart.md); ARQUITECTURA, CHANGELOG, criterios e ingeniería inversa en la fase de cierre | Cumple |

Sin incumplimientos: la sección de complejidad no hace falta.

## Estructura

### Documentación (de este cambio)

```text
specs/0077-reglas-sin-worktrees/
├── spec.md              # /speckit-specify
├── plan.md              # este fichero
├── research.md          # fase 0
├── quickstart.md        # fase 1: cómo comprobarlo
├── checklists/
│   └── requirements.md  # calidad de la spec
└── tasks.md             # fase 2 (/speckit-tasks)
```

Sin `data-model.md` (no cambian datos) ni `contracts/` (no cambia ninguna interfaz: `comprobar.py reglas` sigue con los mismos argumentos y la misma salida).

### Código (raíz del repositorio)

```text
comprobar.py            # _ficheros(): deja fuera .claude/worktrees/; specs(): plan.md y tasks.md solo al cerrar (FR-006); docs(): specs cerradas de los dos formatos (FR-007)
ARQUITECTURA.md         # fila de comprobar.py: la exclusión nueva
```

**Decisión de estructura**: cambian `_ficheros()`, que es la única función que lista los ficheros del proyecto para las reglas (la llama `reglas()`), y la parte de `specs()` que decide qué ficheros faltan. `docs/generar.py` usa `git ls-files`, que ya no ve las copias, así que no cambia.
