# 0010 — Validar el formato de `plan.json` (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-24
- **Tipo:** funcionalidad
- **Resuelve:** 0006/B2 (validar el formato de `plan.json`)
- **Afecta a:** `comprobar.py`, `build_dashboard.py`, skill `cambiar-plan`, regla `plan.md`, `ARQUITECTURA.md`, `README.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

`plan.json` se edita a mano. Hoy solo se comprueba que es JSON válido y que tiene las cuatro secciones. Una fecha mal escrita («2026-11-31»), un tipo de día inexistente («t»: «series»), unos km entre comillas («"8"») o una semana que no existe no dan error: el dashboard se genera y la sesión desaparece del calendario, se pinta sin color o no suma en el total semanal, sin que nadie se entere.

## Objetivo

Al generar el dashboard, cualquier error de formato en `plan.json` se detecta y se explica: en qué sección, en qué entrada y qué está mal.

## Alcance

**Incluye:**
- Nuevo modo `comprobar.py plan` con estas reglas:

  | Sección | Comprobación |
  |---|---|
  | `carreras` | Cada fila tiene 4 campos: fecha válida `AAAA-MM-DD`, nombre no vacío, distancia en texto, provisional `0` o `1`. |
  | `semanas` | Cada fila tiene 8 campos con su tipo (nº entero, lunes, fase, km número, tirada larga número, sesión clave, cuestas, carrera). Los números de semana son consecutivos desde 0. Cada «lunes» es una fecha válida que cae en lunes, y va 7 días después de la anterior. |
  | `detalle` | Cada clave es el número de una semana que existe. Cada paso es `[texto, texto]`. |
  | `dias` | Cada clave es una fecha válida. `t` es un tipo de día conocido (los de `COL` en `build_dashboard.py`). `label` es texto no vacío. `km`, si está, es un número. `w`, si está, es una semana que existe. `st`, si está, es una lista de `[texto, texto]`. `fv`, si está, es una variante conocida (`full`, `soft`, `up`, `gap`, `strong19`). `nota`, si está, es texto. |

- **Avisos** que no paran la generación: un campo desconocido en `dias` (por ejemplo, una errata como `lable`) y una fecha de `dias` fuera del rango de las semanas del plan.
- **Errores** que paran la generación: todo lo demás de la tabla.
- `build_dashboard.py` ejecuta esta validación justo después de cargar `plan.json`, antes de generar nada. Si hay errores, los muestra y se para.
- Los tipos de día se leen del mapa `COL` del propio código, para no tener que mantener dos listas.
- Actualizar el skill `cambiar-plan`, la regla `plan.md`, `ARQUITECTURA.md` y el README.

**No incluye:**
- Validar el contenido de los textos (ritmos, nombres de sesión).
- Corregir automáticamente nada.
- Cambiar el formato de `plan.json`.

## Criterios de aceptación

- [x] CA1 — `comprobar.py plan` pasa sin errores ni avisos con el `plan.json` actual.
- [x] CA2 — Cada uno de estos errores, en una copia de `plan.json`, da su mensaje (sección, entrada y motivo) y código de salida 1: fecha imposible en `dias`, tipo de día desconocido, `km` en texto, `w` de una semana que no existe, lunes que no cae en lunes, semana saltada, clave de `detalle` sin semana, carrera con 3 campos, `provisional` distinto de 0/1, paso de `st` mal formado.
- [x] CA3 — Un campo desconocido en `dias` y una fecha fuera del rango del plan dan **aviso**, no error (código de salida 0).
- [x] CA4 — `build_dashboard.py` se para antes de generar si `plan.json` tiene errores, mostrando los mensajes. Con el `plan.json` actual genera igual que antes.
- [x] CA5 — Si se añade un tipo de día nuevo a `COL`, la validación lo acepta sin tocar `comprobar.py`.
- [x] CA6 — El skill `cambiar-plan`, la regla `plan.md`, `ARQUITECTURA.md` y el README explican la validación.
- [x] CA7 — `0006/B2` queda `hecho (spec 0010, Tn)`.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Diseño

- `comprobar.plan(ruta=None)` devuelve 0 o 1, como los otros modos, e imprime `ERROR`/`AVISO` con la ruta del dato, por ejemplo: `dias.2026-11-31: fecha imposible`.
- `build_dashboard.py`: después de `cargar_plan()`, `if comprobar.plan(ROOT / "plan.json"): sys.exit(...)`.
- Variantes `fv`: lista fija en `comprobar.py` con un comentario que indica dónde se usan en el código. Cambian muy poco.

## Riesgos y datos sensibles

- **Falsos errores** que bloqueen la generación con un plan válido: lo cubre CA1.
- Los mensajes de error citan fechas y nombres de sesión del plan, que ya están en el repositorio. No hay datos de salud.

## Verificación

- CA1: `comprobar.py plan` con el fichero real.
- CA2, CA3: copias manipuladas en el scratchpad.
- CA4: `build_dashboard.py` con una copia rota en lugar del real (y restaurando después), o llamando a la función con la ruta de la copia.
- CA5: copia del código con un tipo nuevo en `COL`.

## Registro de cambios de la spec

- 2026-11-24 — creada (borrador).
- 2026-11-24 — aprobada e implementada. Ajuste durante T2: los números de semana se comparan con la semana anterior y no con la posición, para que un hueco se informe con 3 errores y no con 18.
- 2026-11-24 — cerrada. CA1–CA7 y CA-cierre verificados.
