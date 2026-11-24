# 0005 — Comprobación automática del dashboard y de las specs (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-24
- **Tipo:** funcionalidad
- **Resuelve:** 0003/B3 (comprobación al generar el dashboard) y 0003/B1 (comprobar el cierre de las specs)
- **Afecta a:** `comprobar.py` (nuevo), `build_dashboard.py`, skills `verificar-dashboard` y `cambio-sdd`, `ARQUITECTURA.md`, `README.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Un error en el JavaScript del dashboard (como la `fH` declarada dos veces) lo deja en blanco y nadie se entera hasta abrirlo. Y una spec puede cerrarse con el backlog sin revisar, como pasó con 0001 y 0002.

## Objetivo

Al generar el dashboard, una comprobación avisa si el HTML está roto. Antes de cerrar una spec, otra comprobación avisa si falta algo del proceso.

## Alcance

**Incluye:**
- Un script `comprobar.py` con dos modos:
  - **`dashboard`** sobre `dashboard.html`:
    1. Cada bloque `<script>` de código pasa `node --check`. Detecta errores de sintaxis y declaraciones `const`/`let` duplicadas, como la de `fH`.
    2. Cada bloque `<script type="application/json">` es JSON válido.
    3. Cada pestaña (`#tabs button[data-t]`) tiene su contenedor `<div id>` y su función en el mapa de `setTab()`.
  - **`specs`** sobre `specs/`, para cada spec `cerrada`:
    1. Todos sus criterios están marcados `[x]`.
    2. Todas sus tareas están `hecha`.
    3. Su `backlog.md` tiene la sección «Revisión al cierre».
    4. Si una tarea `hecha` indica un ítem en la columna «Backlog», ese ítem está `hecho` en su spec de origen.
- `build_dashboard.py` ejecuta `comprobar.py dashboard` al terminar. Si falla, lo muestra y sale con error, de modo que `Actualizar dashboard.bat` se para y enseña el fallo.
- El skill `cambio-sdd` ejecuta `comprobar.py specs` antes de cerrar una spec. El skill `verificar-dashboard` lo menciona como primer paso.
- Marcar `0003/B1` y `0003/B3` en su backlog según avancen las tareas.

**No incluye:**
- Comprobar que cada pestaña tiene **contenido** al ejecutarse en el navegador. Eso exige un navegador real y sigue en el skill `verificar-dashboard`. La comprobación automática cubre lo que se puede ver sin ejecutar la página: que el código es válido y que cada pestaña está bien conectada.
- Cambiar el contenido del dashboard.

## Criterios de aceptación

- [x] CA1 — `comprobar.py dashboard` pasa sin errores con el `dashboard.html` actual.
- [x] CA2 — Si se mete una `const` duplicada en una copia del HTML, `comprobar.py dashboard` la detecta y sale con código distinto de 0.
- [x] CA3 — Si a una copia del HTML le falta el contenedor de una pestaña, la comprobación lo detecta.
- [x] CA4 — `build_dashboard.py` ejecuta la comprobación al final y muestra su resultado.
- [x] CA5 — `comprobar.py specs` pasa con las specs actuales y detecta un caso de prueba con la «Revisión al cierre» eliminada.
- [x] CA6 — Los skills `cambio-sdd` y `verificar-dashboard`, `ARQUITECTURA.md` y `README.md` explican la comprobación.
- [x] CA7 — `0003/B1` y `0003/B3` quedan `hecho (spec 0005, Tn)` en el backlog de 0003.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Diseño

- `comprobar.py` sin dependencias nuevas: Python estándar + `node` en el PATH. Si `node` no está, avisa y omite solo esa comprobación.
- Las pruebas de CA2, CA3 y CA5 se hacen sobre copias temporales en el scratchpad, nunca sobre los ficheros reales.
- Salida: una línea por comprobación (`OK` / `ERROR` con el motivo) y código de salida 1 si hay algún error.

## Riesgos y datos sensibles

- El HTML contiene todos los datos personales. `comprobar.py` no copia ni imprime su contenido, solo los mensajes de error de `node` (línea y nombre del identificador).
- Si `node --check` diera falsos positivos, la generación quedaría bloqueada. Se mitiga probándolo con el HTML actual (CA1) antes de engancharlo.

## Verificación

- CA1, CA4: ejecutar `build_dashboard.py`.
- CA2, CA3, CA5: copias manipuladas en el scratchpad.
- CA6: lectura de los ficheros.
- CA7: lectura del backlog de 0003.

## Registro de cambios de la spec

- 2026-11-24 — creada (borrador).
- 2026-11-24 — aprobada por el usuario e implementada tarea a tarea, actualizando el backlog de 0003 en cada paso.
- 2026-11-24 — cerrada. CA1–CA7 y CA-cierre verificados; `comprobar.py specs` pasa incluida esta spec.
