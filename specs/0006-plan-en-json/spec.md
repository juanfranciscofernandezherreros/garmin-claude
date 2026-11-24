# 0006 — Plan de entrenamiento en un fichero JSON (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-24
- **Tipo:** refactor
- **Resuelve:** 0003/B2 (sacar el plan de `build_dashboard.py` a un fichero de datos)
- **Afecta a:** `plan.json` (nuevo), `build_dashboard.py`, `comprobar.py`, skill `cambiar-plan`, regla `plan.md`, `CLAUDE.md`, `ARQUITECTURA.md`, `README.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Cambiar una sesión o una semana del plan obliga a editar código: el diccionario `PLAN` en Python y las excepciones por fecha (`M['AAAA-MM-DD']={...}`) dentro de la función JavaScript `dayPlan()`. Es fácil romper el dashboard con una coma o una comilla.

## Objetivo

Los datos del plan viven en un único `plan.json`. Cambiar una sesión, una semana o una carrera es editar ese fichero, sin tocar código. El dashboard y el Resumen muestran exactamente lo mismo que antes.

## Alcance

**Incluye:**
- `plan.json` en la raíz con cuatro secciones:
  - `carreras`: lo que hoy es `PLAN["races"]`.
  - `semanas`: lo que hoy es `PLAN["weeks"]`, con el mismo formato de lista.
  - `detalle`: lo que hoy es `PLAN["detail"]`.
  - `dias`: las 13 excepciones por fecha de `dayPlan()`, con un campo `nota` opcional para los comentarios que hoy están en el código.
- `build_dashboard.py` lee `plan.json`, convierte las claves de `detalle` a número (las espera `coach.py`) y lo pasa al HTML como hoy.
- `dayPlan()` aplica las excepciones desde los datos (`PL.dias`) en lugar de tenerlas escritas.
- Si `plan.json` no es JSON válido o le falta una sección, `build_dashboard.py` se para con un mensaje claro que dice dónde está el error.
- Actualizar el skill `cambiar-plan`, la regla `plan.md` (también se aplica a `plan.json`), `CLAUDE.md`, `ARQUITECTURA.md` y el README.
- Marcar `0003/B2` según avancen las tareas.

**No incluye:**
- La **semana tipo** (qué toca cada día según el número de semana). Es lógica, no datos, y sigue en `dayPlan()`.
- Los textos de las sesiones que están en el código del front (`GYM`, `STR`, `RACE`, `ZARA`, `steps()`). Van al backlog.
- Cambiar el formato de lista de `semanas` por objetos con nombre. Es `0003/B5`.
- Cambiar ninguna sesión ni ninguna fecha.

## Criterios de aceptación

- [x] CA1 — Existe `plan.json` con `carreras`, `semanas`, `detalle` y `dias`, y `build_dashboard.py` ya no contiene esos datos ni `dayPlan()` las excepciones por fecha.
- [x] CA2 — El calendario día a día que calcula `dayPlan()` es **idéntico** antes y después del cambio, comparado en el navegador para todas las fechas del plan.
- [x] CA3 — El Resumen de `coach.py` es **idéntico** antes y después (mismo diccionario de salida para el mismo día).
- [x] CA4 — Un `plan.json` con un error de sintaxis o sin una sección hace que `build_dashboard.py` se pare con un mensaje que indica el problema. Probado sobre copias.
- [x] CA5 — `comprobar.py dashboard` pasa y la verificación en el navegador no muestra errores de consola.
- [x] CA6 — El skill `cambiar-plan`, la regla `plan.md`, `CLAUDE.md`, `ARQUITECTURA.md` y el README explican que el plan se cambia en `plan.json`.
- [x] CA7 — `0003/B2` queda `hecho (spec 0006, Tn)` en el backlog de 0003.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Diseño

- **Lectura:** `PLAN = cargar_plan(ROOT / "plan.json")`, que devuelve el mismo diccionario de hoy (`races`, `weeks`, `detail` con claves `int`) más `dias`. Los nombres internos (`PL.races`, `PL.weeks`…) no cambian, para no tocar el resto del código.
- **Excepciones en el front:** al final de `dayPlan()`, `Object.entries(PL.dias||{}).forEach(([k,v])=>{const {nota,...d}=v;M[k]=d})`. La `nota` no llega al calendario.
- **Comparación antes y después (CA2, CA3):** antes de tocar nada se guarda en el scratchpad el resultado de `JSON.stringify(dayPlan())` y el diccionario de `coach()`. Después se compara.

## Riesgos y datos sensibles

- **Claves numéricas del detalle:** si no se convierten, el Resumen deja de encontrar la sesión de la semana sin dar error. Lo cubre CA3.
- **Orden de las excepciones:** hoy se aplican en un orden fijo después de la semana tipo. Si se aplicaran antes, la semana tipo las pisaría. Lo cubre CA2.
- `plan.json` contiene el mismo plan que ya estaba en el código, que ya se subía al repositorio privado. No añade datos personales nuevos.

## Verificación

- CA1: lectura de `plan.json` y búsqueda de `M['20` en `build_dashboard.py`.
- CA2: comparación de `JSON.stringify(dayPlan())` en el navegador, antes y después.
- CA3: comparación del diccionario de `coach()` antes y después.
- CA4: copias de `plan.json` rotas en el scratchpad.
- CA5: `comprobar.py dashboard` y skill `verificar-dashboard`.

## Registro de cambios de la spec

- 2026-11-24 — creada (borrador).
- 2026-11-24 — aprobada e implementada. Corrección: las excepciones por fecha eran 12, no 13 como decía el alcance.
- 2026-11-24 — cerrada. CA1–CA7 y CA-cierre verificados. Calendario y Resumen idénticos a la referencia.
