# 0076 — Incorporar Spec Kit como proceso de specs (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-12-06
- **Tipo:** configuración | documentación
- **Afecta a:** `.specify/` (nuevo), `.claude/rules/sdd.md`, `specs/README.md`, `specs/_plantilla/`, `comprobar.py` (`specs`), `docs/generar.py`, `CLAUDE.md`, `ARQUITECTURA.md`, `docs/fuente/`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Los comandos `/speckit-*` (instalados para el usuario, versión 1.4.6) no funcionan en este proyecto: les falta `.specify/` (constitución, plantillas y scripts). El usuario quiere que las specs nuevas se hagan con Spec Kit en vez de con el SDD propio (`spec.md`, `tareas.md` y `backlog.md`).

## Objetivo

A partir de la spec 0077, cada cambio se especifica con Spec Kit: `/speckit-specify` → `/speckit-clarify` (si hace falta) → `/speckit-plan` → `/speckit-tasks` → `/speckit-analyze` → `/speckit-implement`. Todo sale **en español** y numerado con **4 cifras** (`specs/0077-…`), y `comprobar.py` y la ingeniería inversa siguen funcionando. Las 76 specs anteriores se quedan como están.

## Decisiones del usuario (2026-12-06)

1. **Solo Spec Kit** para las specs nuevas: `spec.md`, `plan.md` y `tasks.md` (y lo que añadan `/speckit-plan` y `/speckit-checklist`). Sin `backlog.md` ni `tareas.md`.
2. **Numeración de 4 cifras**, como hasta ahora.
3. **Plantillas y constitución en español.**

## Alcance

**Incluye:**
- **Instalar `.specify/`** con el CLI local (`specify init --here --integration claude --script ps`, versión 1.4.6, sin red), generado en una carpeta temporal y copiado al proyecto **sin** `.claude/skills/speckit-*`. Los comandos se usan desde los skills del usuario, que ya están instalados y son de la misma versión. Así el proyecto sigue con un solo skill propio (`dashboard-al-dia`).
- **Numeración:** en `.specify/scripts/powershell/create-new-feature.ps1`, el formato `{0:000}` pasa a `{0:0000}`. `comprobar.py specs` avisa si una actualización de Spec Kit lo devuelve a 3 cifras.
- **Plantillas en español** en `.specify/templates/overrides/` (spec, plan, tasks y checklist). Spec Kit las usa antes que las suyas y una actualización no las pisa. Se conservan los identificadores que usan los comandos (`FR-001`, `SC-001`, `T001`, `[P]`, `[US1]`) y la estructura de secciones. Se añaden lo propio del proyecto:
  - en `spec.md`: **Estado**, con los mismos estados que hoy; **Pendientes fuera de alcance**, que sustituye a `backlog.md`; **Datos sensibles** (regla `privacidad.md`); y **Registro de cambios de la spec**;
  - en `tasks.md`: una fase final fija de **Registro y cierre** (CHANGELOG, ARQUITECTURA, `docs/criterios.md`, `historial.json`, `python docs/generar.py`, regenerar sin sincronizar y revisar las pestañas, regla `coherencia.md`).
- **Constitución** (`.specify/memory/constitution.md`) en español, sacada de `CLAUDE.md` y `.claude/rules/` sin copiar valores: objetivo de la media, privacidad, español, interfaz sin recursos externos y móvil, coherencia entre pestañas, nada en Garmin sin confirmación, aprobación del usuario antes de implementar y registro. Sus «DEBE» los hace cumplir `/speckit-analyze`.
- **Pendientes de specs antiguas:** los ítems de los `backlog.md` antiguos se quedan donde están. Una tarea nueva que resuelva uno lo cita en su texto (por ejemplo `0075/B1`) y, al marcarla `[X]`, se pone `hecho (spec NNNN, Tnnn)` en el backlog de origen.
- **`comprobar.py specs`** acepta los dos formatos según los ficheros de la carpeta:
  - **SDD antiguo** (`tareas.md` y `backlog.md`): las mismas comprobaciones que hoy.
  - **Spec Kit** (`plan.md` y `tasks.md`): en una spec cerrada, ninguna tarea sin `[X]`, ningún `[NEEDS CLARIFICATION]` y su Registro de cambios con la fecha de cierre; y que una tarea `[X]` que cite `NNNN/Bn` deje ese ítem en `hecho`.
  - En los dos: una carpeta con 3 cifras o sin ninguno de los dos formatos es un error.
- **`docs/generar.py`** reconoce los dos formatos al pintar el historial y la auditoría de ficheros. En `docs/criterios.md`, las specs nuevas usan sus `SC-` y `FR-` como criterio.
- **Documentación:** `sdd.md` (el proceso pasa a Spec Kit; el antiguo queda como histórico), `specs/README.md`, una nota en `specs/_plantilla/` (solo para specs antiguas), `CLAUDE.md` (regla `sdd.md` y lista de ficheros), `ARQUITECTURA.md`, `docs/fuente/` y `python docs/generar.py`.

**No incluye:**
- Convertir las specs 0001–0076 al formato nuevo.
- La extensión `git` de Spec Kit (crear ramas por spec). Las ramas siguen como hoy y la regla `pasar-a-main.md` no cambia.
- Copiar los skills de Spec Kit al proyecto ni cambiarlos.
- Las excepciones de `sdd.md`: las erratas de una línea y los cambios de plan dictados en el chat siguen sin spec («sin spec»).

## Criterios de aceptación

- [x] CA1 — `.specify/` está en el proyecto, sin `.claude/skills/speckit-*`, y `.specify/scripts/powershell/check-prerequisites.ps1 -Json -PathsOnly` responde sin error con una spec en curso (sin ninguna, avisa de que falta, como debe).
- [x] CA2 — Una prueba de `/speckit-specify` en una copia temporal crea `specs/0077-…/spec.md` en español, con la plantilla del proyecto, sin tocar la copia de trabajo.
- [x] CA3 — Las plantillas en español conservan `FR-`, `SC-`, `T001`, `[P]` y `[USn]`, y tienen las secciones propias: Estado, Pendientes fuera de alcance, Datos sensibles, Registro de cambios y la fase de Registro y cierre.
- [x] CA4 — La constitución está en español, sin valores personales ni del plan (ni peso, ni tiempos, ni ritmos), y recoge los principios de `CLAUDE.md` y las reglas.
- [x] CA5 — `comprobar.py specs` sigue en OK con las 76 specs antiguas y, con specs de prueba temporales, detecta: una spec Spec Kit cerrada con tareas sin `[X]`, una con `[NEEDS CLARIFICATION]`, una carpeta de 3 cifras, un ítem `NNNN/Bn` resuelto que no está en `hecho` y el script con `{0:000}`.
- [x] CA6 — `docs/generar.py` genera sin error y `comprobar.py docs` sale en OK, con `.specify/` incluido en la auditoría.
- [x] CA7 — `sdd.md`, `specs/README.md`, `CLAUDE.md` y `ARQUITECTURA.md` describen el proceso nuevo y coinciden entre sí. `comprobar.py reglas` sale en OK.
- [x] CA8 — Generación (`build_dashboard.py`, sin sincronizar) con todo en OK. El dashboard no cambia.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

- **Instalación** en `%TEMP%`, no en el proyecto, para elegir qué se copia: `.specify/` entero, incluido su `.gitignore`, que deja fuera `feature.json`, el puntero local a la spec en curso.
- **Plantillas** con `overrides/` (prioridad 1 de `Resolve-Template`) en vez de editar `.specify/templates/`, que el CLI puede reescribir.
- **Numeración:** solo cambia el formato del número. `Get-HighestNumberFromSpecs` ya lee números de 3 o más cifras, así que tras la 0076 propone la 0077.
- **`comprobar.py specs`:** el formato se decide por los ficheros de la carpeta. El código de ahora pasa a una función propia, sin cambios, para las antiguas.
- **Descartado:** copiar los skills al proyecto, porque duplicaría los del usuario y rompería «un solo skill». También mantener `backlog.md` y `tareas.md` en las specs nuevas: el usuario eligió Solo Spec Kit.

## Riesgos y datos sensibles

- **Actualizar Spec Kit** puede devolver la numeración a 3 cifras: lo detecta `comprobar.py specs`. Las plantillas en `overrides/` no se pisan.
- **La constitución** no lleva datos de salud, peso ni objetivos con valores (regla `privacidad.md`), solo principios.
- **Comandos en inglés:** los skills escriben en inglés por defecto. Lo evitan la constitución («todo en español») y las plantillas en español.
- No se toca nada de Garmin ni de Supabase.

## Verificación

- CA1: listado de `.specify/` y `check-prerequisites.ps1 -Json -PathsOnly`.
- CA2: copia temporal del repositorio (`git worktree` en `%TEMP%`), `create-new-feature.ps1` con la plantilla del proyecto. Se borra al acabar.
- CA3 y CA4: lectura de las plantillas y la constitución, y búsqueda de números de peso o ritmo en la constitución.
- CA5: `comprobar.py specs` con la carpeta real y con una carpeta `specs` temporal con los casos malos.
- CA6 a CA8: `docs/generar.py`, `comprobar.py docs`, `reglas` y `specs`, y `build_dashboard.py`.

## Registro de cambios de la spec

- 2026-12-06 — creada como borrador a petición del usuario («instalar Spec Kit»), con sus decisiones: Solo Spec Kit, 4 cifras y español.
- 2026-12-06 — aprobada por el usuario.
- 2026-12-06 — CA1 precisado: sin spec en curso, `check-prerequisites.ps1` avisa (es lo esperado); se prueba con `SPECIFY_FEATURE_DIRECTORY`. Para que las specs antiguas sigan en verde en la auditoría, `sdd.md` conserva una sección sobre su formato. `comprobar.py reglas` deja fuera `.specify/` (scripts de terceros) y `docs/generar.py` describe solos sus ficheros de serie.
- 2026-12-06 — implementada, verificada y cerrada. La prueba de creación usa el script de `/speckit-specify` en una copia; el comando completo se estrenará con la primera spec nueva.
