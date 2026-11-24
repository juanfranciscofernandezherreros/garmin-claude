# 0023 — Comprobación automática de que el HTML de ingeniería inversa está al día (SDD)

- **Estado:** cerrada (aprobada por el usuario: «Primero haz lo que queda», 24/11)
- **Fecha:** 2026-11-24
- **Tipo:** funcionalidad (herramienta de comprobación)
- **Resuelve:** 0022/B1 (comprobar automáticamente que el HTML de `docs/` menciona cada fichero del repositorio y cada modo de `comprobar.py`)
- **Afecta a:** `comprobar.py` (modo nuevo `docs`, ejecutado también desde `specs`), `docs/ingenieria-inversa.html` (historial y auditoría con las specs 0022 y 0023), skill `documentar-cambios`, `ARQUITECTURA.md`, `README.md`, `CHANGELOG.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

`docs/ingenieria-inversa.html` está escrito a mano. Si se añade un fichero, una pestaña, un skill o un modo de comprobación y nadie actualiza el HTML, se queda atrás sin que nada avise.

## Objetivo

Al cerrar una spec, una comprobación dice exactamente qué le falta al HTML para estar al día con el código.

## Alcance

**Incluye:**
- **`comprobar.py docs [ruta_html]`**: da error si el HTML no menciona alguna de estas cosas:
  - cada fichero de git (salvo `specs/`);
  - cada modo de `comprobar.py`;
  - cada pestaña (`data-t`) de `build_dashboard.py`;
  - cada skill de `.claude/skills/` y cada regla de `.claude/rules/`;
  - cada sección de `plan.json` y cada parte de `textos`;
  - cada hueco de `HUECOS`;
  - cada spec cerrada, en el historial y en la auditoría.
  - También da error si carga algún recurso externo (`http`, `src=`, `@import`).
- **`comprobar.py specs`** lo ejecuta al final, después de `reglas`. Si el HTML no existe, da aviso, no error.
- **Actualizar el HTML:** la spec 0022 (ya cerrada) entra en la auditoría, y la 0023 en el historial.
- Skill `documentar-cambios`, `ARQUITECTURA.md`, `README.md` y `CHANGELOG.md`.

**No incluye:**
- Generar el HTML automáticamente. Sigue escrito a mano; la comprobación dice qué falta.
- Comprobar que lo que dice el HTML es correcto frente a cada criterio de cada spec. Eso es la auditoría completa, que irá en su propia spec.

## Criterios de aceptación

- [x] CA1 — `comprobar.py docs` pasa con el HTML actualizado.
- [x] CA2 — Falla con un mensaje claro, que nombra lo que falta, en cada una de estas copias:
  - sin un fichero;
  - sin un modo;
  - sin una pestaña;
  - sin un skill;
  - sin una spec cerrada;
  - con un recurso externo.
- [x] CA3 — `comprobar.py specs` incluye `docs`, y sin el HTML solo avisa.
- [x] CA4 — El HTML tiene la 0022 en la auditoría y la 0023 en el historial, y abre sin errores de consola.
- [x] CA5 — `0022/B1` queda `hecho (spec 0023, Tn)`.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Diseño

- **Fuentes**, que son las mismas que usó la spec 0022 para su cruce:
  - `git ls-files`;
  - el diccionario `modos` de `comprobar.py`;
  - `data-t` de `build_dashboard.py`;
  - las carpetas de skills y los ficheros de reglas;
  - las claves de `plan.json`;
  - `HUECOS`.
- **Specs cerradas:** las que tienen `Estado: cerrada` en `spec.md`. Se buscan como número de 4 cifras en el historial y en la tabla de auditoría.
- **Sin `git`** (por ejemplo, en una copia sin repositorio): aviso y se salta solo la parte de ficheros.

## Riesgos y datos sensibles

- **Falsos positivos** por nombres que aparecen dentro de otros (por ejemplo, `plan` dentro de `plan.json`): para los ficheros y las pestañas se busca el nombre entre etiquetas `<code>`.
- Sin datos personales: solo se leen nombres de ficheros y claves.

## Verificación

- CA1 y CA3: ejecutar `docs` y `specs`.
- CA2: copias del HTML en el scratchpad, cada una con un hueco provocado.
- CA4: navegador del panel.

## Registro de cambios de la spec

- 2026-11-24 — creada y aprobada (el usuario pidió hacer lo pendiente antes de la auditoría completa).
- 2026-11-24 — implementada y cerrada. CA1–CA5 y CA-cierre verificados. Se excluyen de «recursos externos» las direcciones locales (127.0.0.1, localhost), que el HTML cita para `serve.py`.
