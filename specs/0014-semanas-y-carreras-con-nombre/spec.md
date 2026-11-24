# 0014 — Semanas y carreras de `plan.json` como objetos con nombre (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-24
- **Tipo:** refactor (cambia el formato de `plan.json`)
- **Resuelve:** 0007/B1 (`semanas` y `carreras` de `plan.json` como objetos con nombre)
- **Afecta a:** `plan.json`, `build_dashboard.py` (`cargar_plan` y unos 15 sitios del JS), `coach.py`, `comprobar.py` (modo `plan`), regla `plan.md`, skill `cambiar-plan`, `ARQUITECTURA.md`, `CHANGELOG.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

En `plan.json`, cada semana y cada carrera son una lista de valores en orden fijo:

```json
[3, "2026-12-07", "Afinado", 22, 0, "Mié: 5x300 m", "Sin cuestas (semana de carrera)", "Alcobendas 10K (dom 13)"]
["2026-11-22", "Zara Athleticz Speed Run", "10K", 0]
```

- Para saber qué es el `0` hay que contar posiciones y mirar la documentación (es la tirada larga en km).
- El código lee por posición (`w[3]`, `w[4]`, `r[2]`…) en el dashboard y en `coach.py`. Si alguien añade o cambia de orden un campo, todo se desplaza sin ningún error.

## Objetivo

Cada semana y cada carrera se leen y se editan por su nombre, en el fichero y en el código:

```json
{"n": 3, "lunes": "2026-12-07", "fase": "Afinado", "km": 22, "larga": 0, "clave": "Mié: 5x300 m", "cuestas": "Sin cuestas (semana de carrera)", "carrera": "Alcobendas 10K (dom 13)"}
{"fecha": "2026-11-22", "nombre": "Zara Athleticz Speed Run", "distancia": "10K", "provisional": 0}
```

## Alcance

**Incluye:**
- `plan.json`: las 22 semanas y las 6 carreras pasan a objetos con los nombres de arriba. Se convierten con un script, sin cambiar ningún valor.
- `build_dashboard.py`: `PL.weeks` y `PL.races` son objetos. Todos los accesos por posición pasan a nombre (`w.km`, `r.fecha`…), incluidas las desestructuraciones de `dayPlan()` y `steps()`.
- `coach.py`: igual (`w["km"]`, `r["fecha"]`…).
- `comprobar.py plan`: valida los objetos (campos obligatorios, tipo de cada uno; aviso si hay un campo desconocido, como ya hace con `dias`). Los mensajes nombran el campo.
- `_info` de `plan.json`, regla `plan.md`, skill `cambiar-plan`, `ARQUITECTURA.md` (§4.1, §6.1, §10) y `CHANGELOG.md`.

**No incluye:**
- `detalle`, `dias` y `textos`: ya tienen nombres o no los necesitan.
- `PL.pred`, `PL.lt`, `PL.vo2` y `weight.series` (backlog 0007/B2).
- Cambiar ningún valor del plan.

## Criterios de aceptación

- [x] CA1 — En `plan.json`, `semanas` y `carreras` son objetos con los nombres del objetivo, y los valores son los mismos que antes (comprobado convirtiendo de vuelta a listas y comparando).
- [x] CA2 — No queda ningún acceso por posición a semanas o carreras en `build_dashboard.py` ni en `coach.py`.
- [x] CA3 — El dashboard muestra exactamente lo mismo: huellas SHA-256 iguales antes y después del HTML de las 7 pestañas, de `dayPlan()`, de `steps()` en todos los días y de la ficha de Zara.
- [x] CA4 — El Resumen (`PL.coach`) es idéntico antes y después (huella del JSON).
- [x] CA5 — `comprobar.py plan` pasa con el plan real y falla con un mensaje que nombra el campo si falta uno, si tiene un tipo equivocado o si una semana sigue en formato de lista. Un campo desconocido da aviso.
- [x] CA6 — El dashboard carga sin errores de consola en escritorio y en móvil.
- [x] CA7 — Regla `plan.md`, skill `cambiar-plan`, `_info` y `ARQUITECTURA.md` muestran el formato nuevo.
- [x] CA8 — `0007/B1` queda `hecho (spec 0014, Tn)`.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Diseño

**Nombres** (en español, como el resto de `plan.json`):

| Semana | Antes | | Carrera | Antes |
|---|---|---|---|---|
| `n` | `w[0]` | | `fecha` | `r[0]` |
| `lunes` | `w[1]` | | `nombre` | `r[1]` |
| `fase` | `w[2]` | | `distancia` | `r[2]` |
| `km` | `w[3]` | | `provisional` | `r[3]` |
| `larga` | `w[4]` | | | |
| `clave` | `w[5]` | | | |
| `cuestas` | `w[6]` | | | |
| `carrera` | `w[7]` | | | |

- **Python:** `cargar_plan()` pasa las listas tal como vienen (ya son objetos). Por dentro siguen llamándose `PLAN["weeks"]` y `PLAN["races"]`.
- **JS:** `const [n,s,ph,km,lg,key,hill,race]=w` pasa a `const {n,lunes:s,fase:ph,km,larga:lg,clave:key,cuestas:hill}=w`. Así el cuerpo de `dayPlan()` y `steps()` no cambia. En el resto, `w[1]` → `w.lunes`, `r[0]` → `r.fecha`, etc.
- **`coach.py`:** `for rd, name, dist, _prov in …` pasa a leer `r["fecha"]`, `r["nombre"]`, `r["distancia"]`.
- **Formato del fichero:** `json.dumps(indent=1)`, como ahora. Cada semana ocupa 10 líneas en vez de 10 líneas de valores sueltos; el fichero no crece mucho y se lee mejor.
- **Descartado: convertir solo al cargar** (objetos en el fichero, listas por dentro). Dejaría los accesos por posición en el código, que es la mitad del problema.

## Riesgos y datos sensibles

- **Un acceso por posición olvidado** daría `undefined` en el JS o un `KeyError` en Python. Lo detectan CA2 (búsqueda en el código) y CA3/CA4 (salida idéntica).
- **Confundir `w.km` con `p.km`** (km de la semana frente a km del día) en `dayPlan()`: la desestructuración con los mismos nombres de variable de ahora evita tocar el cuerpo.
- **Cambiar un valor al convertir:** CA1 lo comprueba volviendo a listas.
- **Formato que edita el usuario:** a partir de aquí, una semana nueva se escribe como objeto. La regla, el skill y `comprobar.py` lo dicen y lo exigen.
- Sin datos personales.

## Verificación

- Antes de cambiar nada: huellas de las 7 pestañas, `dayPlan()`, `steps()`, ficha de Zara y `PL.coach`, guardadas en el scratchpad.
- Después: las mismas huellas (CA3, CA4).
- CA1: script que convierte de vuelta y compara con la copia de `plan.json` de antes.
- CA2: `grep` de `w\[[0-9]`, `r\[[0-9]`, `wk\[`, `nx\[`, `rc\[`, `cw\[` y de las desestructuraciones en los dos ficheros.
- CA5: `comprobar.py plan` con el real y con copias rotas.
- CA6: skill `verificar-dashboard`.

## Registro de cambios de la spec

- 2026-11-24 — creada (borrador).
- 2026-11-24 — aprobada, implementada y cerrada. CA1–CA8 y CA-cierre verificados. CA2 se amplió durante la verificación: además de los accesos `x[n]`, se buscaron desestructuraciones de una semana como lista (`a, b, … = cur` en `coach.py`), que con objetos fallaban sin error; las detectó CA4.
