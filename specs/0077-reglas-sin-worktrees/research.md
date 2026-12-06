# Investigación: La comprobación de reglas no mira las copias de trabajo

## 1. Qué se excluye y cómo

- **Decisión**: en `_ficheros()`, saltar toda ruta relativa cuyas dos primeras partes sean `.claude` y `worktrees`, junto a las exclusiones que ya tiene y con un comentario que cite la spec 0077.
- **Por qué**: es donde la aplicación crea las copias de trabajo (y lo que ignora `.git/info/exclude`). Mirar las dos primeras partes deja fuera solo esa carpeta: `.claude/rules/`, `.claude/skills/` y `.claude/launch.json` siguen contando.
- **Alternativas descartadas**:
  - Añadir `.claude` a `EXCLUIR`: dejaría fuera también las reglas y los skills.
  - Listar los ficheros con `git ls-files` en vez de recorrer la carpeta: la comprobación dejaría de ver un `.py` nuevo aún sin añadir a git, que es justo lo que tiene que detectar al cerrar una spec. (`docs/generar.py` lo resuelve sumando `--others --exclude-standard`, pero eso dependería de los ignorados de git y cambiaría el comportamiento con `data/`, `.venv` y otros.)
  - Detectar las copias por su fichero `.git` (un fichero, no una carpeta): más general, pero más difícil de leer y de probar; las copias de Claude siempre están en el mismo sitio.

## 2. Dentro de una copia de trabajo

- **Decisión**: no hace falta nada especial. La ruta se calcula desde la raíz que se comprueba; dentro de una copia, su raíz es la propia copia y no tiene `.claude/worktrees/` dentro.
- **Por qué**: cumple FR-004 sin código extra.

## 3. Rendimiento

- **Decisión**: no se cambia la forma de recorrer (`rglob` y filtro después), igual que con `.venv` y `node_modules`.
- **Por qué**: el fallo es de resultado, no de tiempo. Cambiar a `os.walk` con poda sería un cambio mayor del que pide la spec.
- **Alternativa descartada**: podar el recorrido. Si algún día tarda demasiado, va en una spec aparte.

## 4. Cómo probarlo sin tocar la carpeta del usuario

- **Decisión**: probar `reglas()` con una carpeta temporal que tenga `.claude/rules/` copiado del proyecto, los `.py` y `.bat` del proyecto y una `.claude/worktrees/copia/` falsa con `.py` sin regla. Además, una ejecución real desde la carpeta principal tras pasar el cambio a main.
- **Por qué**: reproduce el fallo y el arreglo sin crear ni borrar copias de trabajo reales.

## 5. Specs de Spec Kit a medio hacer (FR-006)

- **Decisión**: en `specs()`, si la carpeta es de Spec Kit (tiene `plan.md` o `tasks.md`, o solo `spec.md`), no se listan los ficheros que faltan mientras no esté cerrada. Al cerrarla, la comprobación que ya existe («cerrada sin …») los exige.
- **Por qué**: Spec Kit crea los ficheros por fases (`spec.md`, luego `plan.md`, luego `tasks.md`); exigirlos antes de tiempo hace fallar la comprobación en mitad del flujo normal.
- **Alternativa descartada**: exigir `tasks.md` solo si hay `plan.md` y el estado es `en curso`. Más reglas sin ganar nada: lo que importa es el cierre.
