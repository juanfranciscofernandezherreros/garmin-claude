# 0001 — Reglas del proyecto en `.claude/rules/` (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-24
- **Tipo:** documentación
- **Afecta a:** `.claude/rules/` (nuevo), `CLAUDE.md`, `ARQUITECTURA.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Todas las reglas están en un único `CLAUDE.md`, mezclando lo general (idioma, privacidad) con lo específico de cada zona del código (plan, interfaz, scripts de Garmin). Claude no distingue cuándo aplica cada una, y el fichero crece sin orden.

## Objetivo

Separar las reglas por tema en `.claude/rules/`. Las reglas generales siguen en todo momento. Las específicas solo se aplican cuando se toca la zona que les corresponde.

## Alcance

**Incluye:**
- Crear reglas por tema en `.claude/rules/`, cada una con un `paths:` cuando aplique.
- Dejar en `CLAUDE.md` solo lo general y un índice de las reglas.
- Actualizar `ARQUITECTURA.md` (inventario) y el registro del changelog.

**No incluye:**
- Cambiar ningún código ni ningún skill.
- Cambiar el comportamiento de la rutina manual.

## Reglas propuestas

| Fichero | Se aplica a | Contenido |
|---|---|---|
| `privacidad.md` | siempre | Datos de salud, peso y credenciales. Qué no subir a git ni a servicios externos. |
| `sdd.md` | siempre | Proceso de spec, aprobación, backlog, tareas y registro. |
| `python.md` | `**/*.py` | `.venv` siempre, `encoding="utf-8"` al leer y escribir JSON, sin escribir en Garmin sin confirmación, pausas entre llamadas a la API. |
| `plan.md` | `build_dashboard.py` | Cambios del plan en `dayPlan()` y `PLAN`, fechas `YYYY-MM-DD`, y actualizar la tabla de índices (§4.1) si cambia un array. |
| `interfaz.md` | `ui/**`, `build_dashboard.py` | Sin librerías ni recursos externos, texto en español, comprobar 375 px sin scroll horizontal, sin funciones duplicadas en el `<script>`. |
| `resumen.md` | `coach.py` | Textos en español, sin diagnósticos médicos, cifras redondeadas, umbrales documentados en `ARQUITECTURA.md` §5.3. |
| `lanzadores.md` | `*.bat` | `run_sync.bat` sin pausas ni ventanas, rutas relativas con `%~dp0`, la salida a `sync_output.log`. |

## Criterios de aceptación

- [x] CA1 — Existe `.claude/rules/` con las siete reglas de la tabla.
- [x] CA2 — Las reglas con `paths:` tienen un patrón válido que coincide con los ficheros indicados (`ui/**` 2 ficheros, `build_dashboard.py` 1, `coach.py` 1, `*.bat` 2, `**/*.py` 782 incluido `.venv`; ver backlog B3).
- [x] CA3 — `CLAUDE.md` queda con las reglas generales y un índice que enlaza a `.claude/rules/`.
- [x] CA4 — Cada regla de la `CLAUDE.md` anterior tiene su sitio: idioma y entorno en `CLAUDE.md`, privacidad en `privacidad.md`, SDD en `sdd.md`, plan y fechas en `plan.md`, Python y pausas en `python.md`, interfaz y móvil en `interfaz.md`, `coach.py` en `resumen.md`, lanzadores en `lanzadores.md`.
- [x] CA5 — `ARQUITECTURA.md` lista la carpeta y cada fichero en el inventario.

## Diseño

- Cada fichero de regla empieza con frontmatter. Si la regla es general, no lleva `paths:`.
- `CLAUDE.md` conserva idioma, entorno y la rutina manual. Todo lo demás pasa a `rules/`.
- Se mantiene una sola fuente de verdad: cada regla vive en un único sitio.

## Riesgos y datos sensibles

- Si un `paths:` está mal escrito, la regla no se aplica y nadie se entera. Se verifica con CA2.
- Mover reglas puede dejar alguna fuera. Se compara el contenido antes y después (CA4).
- Las reglas no deben incluir datos personales concretos.

## Verificación

- Revisión de cada fichero contra la lista de CA.
- Comprobar que cada `paths:` coincide con al menos un fichero del proyecto (con `Glob`).
- Lectura de `CLAUDE.md` para confirmar el índice.

## Registro de cambios de la spec

- 2026-11-24 — creada (borrador).
- 2026-11-24 — aprobada por el usuario. Implementada tarea a tarea y verificada.
- 2026-11-24 — cerrada. Pendientes en backlog (B3 añadido por la verificación de CA2).
