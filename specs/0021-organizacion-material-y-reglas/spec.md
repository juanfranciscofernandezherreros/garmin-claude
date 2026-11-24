# 0021 — Script de material a `scripts/material/` y decisión sobre reglas pendientes (SDD)

- **Estado:** cerrada (aprobada de antemano por el usuario junto con todo el backlog pendiente, 24/11; la decisión de 0002/B1 quedó a criterio de Claude)
- **Fecha:** 2026-11-24
- **Tipo:** organización
- **Resuelve:**
  - 0002/B1: `assign_novablast.py` a `scripts/material/` y a git;
  - 0001/B1: reglas para `cambio-sdd` y los skills de Garmin;
  - 0001/B2: regla de formato de `specs/`.
- **Afecta a:** `assign_novablast.py` → `scripts/material/assign_novablast.py` (más `README.md` de la carpeta), `.gitignore`, `.claude/rules/python.md`, skill `actualizar-dashboard`, `ARQUITECTURA.md`, `CHANGELOG.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

- `assign_novablast.py` escribe en Garmin (crea una zapatilla y la asigna a carreras) y es el único script de escritura que:
  - sigue en la raíz;
  - está fuera de git;
  - no tiene la protección `--ejecutar`.
- Quedan dos ítems de la spec 0001 que piden **decidir** si hacen falta más reglas.

## Decisiones

- **0002/B1 → se hace.**
  - El script no tiene credenciales ni datos de salud: usa la sesión de `.garmin_tokens`, que sigue fuera de git.
  - Pasa a `scripts/material/assign_novablast.py`, con la protección `--ejecutar` y `ROOT = Path(__file__).resolve().parents[2]`, como los de `scripts/entrenamientos/`.
  - Su descripción se deja en genérico (sin nombrar la carrera anterior).
  - No cambia lo que hace.
- **0001/B1 → descartado.**
  - El proceso de `cambio-sdd` ya es una regla que se aplica siempre (`sdd.md`).
  - Lo que importa de los skills de Garmin (no escribir sin confirmación, protección `--ejecutar`, pausas de la API) ya está en `python.md`, que se aplica a todos los scripts.
  - Una regla más repetiría lo mismo en otro sitio.
- **0001/B2 → descartado.** El formato de `specs/` ya lo fijan:
  - la plantilla `specs/_plantilla/`;
  - la regla `sdd.md`;
  - `comprobar.py specs`, que lo comprueba en cada cierre.

## Alcance

**Incluye:**
- Mover y proteger el script, quitarlo de `.gitignore` y añadirlo a git, con un `README.md` corto en `scripts/material/`.
- `python.md`: quitar `assign_novablast.py` de `paths:` (lo cubre `scripts/**/*.py`) y actualizar la ruta en el texto.
- Skill `actualizar-dashboard`, `ARQUITECTURA.md` (inventario, `.gitignore`, riesgo 7) y `CHANGELOG.md`.
- Marcar `0001/B1` y `0001/B2` como `descartado` con su motivo.

**No incluye:**
- Ejecutar el script con `--ejecutar`.
- Cambiar la zapatilla en Garmin.

## Criterios de aceptación

- [x] CA1 — `scripts/material/assign_novablast.py` sin `--ejecutar` sale con su descripción y «no se ha tocado Garmin», **antes** de crear el cliente de Garmin. El resto del código es el mismo (diff revisado).
- [x] CA2 — No queda `assign_novablast.py` en la raíz; `.gitignore` ya no lo excluye; `git status` lo muestra para añadir y no contiene credenciales.
- [x] CA3 — `comprobar.py reglas` pasa (el script lo cubre `scripts/**/*.py`) y `python.md` ya no lista la ruta antigua.
- [x] CA4 — `ARQUITECTURA.md`, `python.md` y el skill `actualizar-dashboard` usan la ruta nueva; no quedan menciones a la antigua fuera de specs y changelog.
- [x] CA5 — `0002/B1` → `hecho (spec 0021, T1)`; `0001/B1` y `0001/B2` → `descartado` con motivo.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Riesgos y datos sensibles

- **Ejecutarlo por error:** la protección `--ejecutar` va antes de `Garmin()`. Para la prueba solo se ejecuta sin opciones.
- **Subir algo privado:** el script se lee entero antes de añadirlo; no tiene tokens, contraseñas, IDs de actividades ni datos de salud. La marca y el modelo de la zapatilla ya aparecen en `ARQUITECTURA.md`.

## Verificación

- CA1: ejecutar sin opciones y comparar el diff con el original (guardado en el scratchpad).
- CA2: `ls`, `git status`, `git check-ignore`.
- CA3: `comprobar.py reglas`.
- CA4: `grep`.

## Registro de cambios de la spec

- 2026-11-24 — creada y aprobada (aprobación previa del usuario para todo el backlog pendiente).
- 2026-11-24 — implementada y cerrada. CA1–CA5 y CA-cierre verificados. Se añadió también `scripts/material/` a los ficheros clave de `CLAUDE.md`.
