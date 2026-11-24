# 0011 — Reglas de Python y lanzadores sin los ficheros de `.venv` (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-24
- **Tipo:** configuración
- **Resuelve:** 0001/B3 (la regla `python.md` también se aplica a `.venv`)
- **Afecta a:** `.claude/rules/python.md`, `.claude/rules/lanzadores.md`, `CLAUDE.md`, `ARQUITECTURA.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Las reglas con `paths:` se aplican a los ficheros que coinciden con su patrón:
- `python.md` usa `**/*.py`, que coincide con los 14 ficheros del proyecto **y con 769 de `.venv`** (bibliotecas instaladas).
- `lanzadores.md` usa `*.bat`, que coincide con los 2 lanzadores del proyecto **y con `.venv/Scripts/activate.bat` y `deactivate.bat`**.

Comprobado el 24/11 con la herramienta de búsqueda del proyecto: `*.py` también coincide con ficheros en subcarpetas, así que acortar el patrón no basta.

## Objetivo

Cada regla se aplica solo a los ficheros del proyecto, nunca a los de `.venv`.

## Alcance

**Incluye:**
- `python.md`: `paths:` con los 9 ficheros `.py` de la raíz por su nombre y `scripts/**/*.py`.
- `lanzadores.md`: `paths:` con los 2 `.bat` del proyecto por su nombre.
- Una nota en las dos reglas y en `ARQUITECTURA.md` §12: un fichero `.py` o `.bat` nuevo en la raíz hay que añadirlo a su regla.
- Actualizar la tabla de reglas de `CLAUDE.md`.

**No incluye:**
- Una comprobación automática de que todos los ficheros del proyecto están cubiertos por su regla (backlog B1).
- Cambiar el contenido de las reglas.

## Criterios de aceptación

- [x] CA1 — Los patrones de `python.md` coinciden con los 14 ficheros `.py` del proyecto y con **0** de `.venv`.
- [x] CA2 — Los patrones de `lanzadores.md` coinciden con los 2 `.bat` del proyecto y con **0** de `.venv`.
- [x] CA3 — Ningún nombre de fichero listado existe también dentro de `.venv` (si existiera, el patrón por nombre lo cogería).
- [x] CA4 — Las reglas y `ARQUITECTURA.md` §12 dicen que un `.py` o `.bat` nuevo en la raíz se añade a la regla.
- [x] CA5 — `CLAUDE.md` muestra los patrones nuevos en su tabla de reglas.
- [x] CA6 — `0001/B3` queda `hecho (spec 0011, Tn)`.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Diseño

```yaml
# python.md
paths:
  - "assign_novablast.py"
  - "backfill_stats.py"
  - "build_dashboard.py"
  - "coach.py"
  - "comprobar.py"
  - "garmin_details.py"
  - "garmin_login.py"
  - "garmin_sync.py"
  - "serve.py"
  - "scripts/**/*.py"

# lanzadores.md
paths:
  - "run_sync.bat"
  - "Actualizar dashboard.bat"
```

## Riesgos y datos sensibles

- **El emparejador de Claude Code** puede no ser exactamente el de la herramienta de búsqueda. La verificación usa la herramienta de búsqueda y `find`, que son lo que tenemos; los nombres exactos funcionan igual con cualquier emparejador que acepte rutas relativas o nombres de fichero.
- **Ficheros nuevos sin regla:** un script nuevo en la raíz no tendría la regla de Python hasta añadirlo. Se mitiga con la nota de CA4 y el backlog B1.
- Sin datos personales.

## Verificación

- CA1, CA2: herramienta de búsqueda con cada patrón, contando coincidencias dentro y fuera de `.venv`.
- CA3: `find .venv -name` con cada nombre.
- CA4, CA5: lectura.

## Registro de cambios de la spec

- 2026-11-24 — creada (borrador).
- 2026-11-24 — aprobada, implementada y cerrada. CA1–CA6 y CA-cierre verificados con la herramienta de búsqueda y `find`.
