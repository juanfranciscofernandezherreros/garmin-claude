# 0015 — Umbral, VO2 máx, predicciones y peso como objetos con nombre (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-24
- **Tipo:** refactor
- **Resuelve:** 0007/B2 (`PL.pred`, `PL.lt`, `PL.vo2` y `weight.series` como objetos con nombre)
- **Afecta a:** `build_dashboard.py` (cómo se construyen esos cuatro bloques y unos 10 sitios del JS: `ltCard`, `ltCharts`, `vo2Card`, `predCard`, `renderNu`, gráficas de Forma), `coach.py`, `ARQUITECTURA.md`, `CHANGELOG.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Son los últimos datos del dashboard que se leen por posición. Todos salen de `data/` al generar; el usuario no los edita.

| Dato | Hoy | Se lee como |
|---|---|---|
| `PL.lt` (umbral de lactato) | `[fecha, m/s, FC, W]` | `r[1]`, `r[2]`, `r[3]`, y un índice `i` que recorre los tres |
| `PL.vo2` | `[fecha, valor]` | `a[1]`, `v[0]` |
| `PL.pred` (predicciones de Garmin, en segundos) | `[fecha, 5K, 10K, media, maratón]` | `a[i]`, `p[3]`, `before[-1][2]` |
| `PL.weight.series` | `[fecha, kg]` | `s.at(-1)[1]`, `ws[-1][1]` |

Es el mismo riesgo que resolvieron las specs 0007 y 0014: un campo movido desplaza el resto sin dar error.

## Objetivo

Los cuatro bloques son listas de objetos y todo el código los lee por nombre. El dashboard y el Resumen muestran exactamente lo mismo.

## Alcance

**Incluye:**
- En `build_dashboard.py` (Python), los cuatro bloques se construyen como objetos:

  | Dato | Objeto |
  |---|---|
  | `PL.lt` | `{fecha, velocidad, fc, potencia}` (velocidad en m/s) |
  | `PL.vo2` | `{fecha, valor}` |
  | `PL.pred` | `{fecha, t5k, t10k, media, maraton}` (segundos) |
  | `PL.weight.series` | `{fecha, kg}` |

- En el JS, `ltCard`, `ltCharts`, `ltPts`, `vo2Card`, `predCard`, `ago()`, las gráficas de VO2 y de predicción, `renderNu` y la tarjeta de potencia (W/kg) leen por nombre. Las tablas internas `LTS` y `DS`, que hoy guardan un índice, guardan la clave.
- `coach.py`: VO2, predicciones y peso por nombre.
- `ARQUITECTURA.md` §4.1 y §10, regla `plan.md` (sección de índices posicionales) y `CHANGELOG.md`.

**No incluye:**
- El fichero de pesajes a mano `data/weight/manual.json`: sigue como está (`[fecha, kg]`). Se convierte al leerlo.
- Nada de `plan.json`.

## Criterios de aceptación

- [x] CA1 — Los cuatro bloques llegan al HTML como listas de objetos con los nombres de la tabla.
- [x] CA2 — No queda ningún acceso por posición ni desestructuración como lista de esos bloques en `build_dashboard.py` ni en `coach.py`.
- [x] CA3 — Huellas SHA-256 iguales antes y después de las 7 pestañas (con las gráficas de Forma y de peso), de `dayPlan()`, de `steps()` en todos los días y de las fichas de Zara y Alcobendas.
- [x] CA4 — El Resumen es idéntico: `coach.py` viejo (con los bloques convertidos a listas) y nuevo dan el mismo resultado con los mismos datos.
- [x] CA5 — Los valores son los mismos: cada bloque, convertido de vuelta a listas, es igual al que se generaba antes.
- [x] CA6 — El dashboard carga sin errores de consola en escritorio y en móvil.
- [x] CA7 — `ARQUITECTURA.md` y la regla `plan.md` dicen que ya no quedan datos leídos por posición.
- [x] CA8 — `0007/B2` queda `hecho (spec 0015, Tn)`.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Diseño

```python
# build_dashboard.py
LT.setdefault(x["from"], {"fecha": x["from"], "velocidad": None, "fc": None, "potencia": None})[clave] = f(x["value"])
PLAN["lt"] = sorted(LT.values(), key=lambda r: r["fecha"])
PLAN["vo2"] = sorted(({"fecha": …, "valor": …} for …), key=lambda r: r["fecha"])
PLAN["pred"] = [{"fecha": …, "t5k": …, "t10k": …, "media": …, "maraton": …} …]
WEIGHT["series"] = [{"fecha": d, "kg": w} for d, w in sorted(…)]   # se ordena como hoy y se convierte al final
```

```js
const LTS=[['Ritmo','velocidad','#f97316'],['FC','fc','#ef4444'],['Potencia','potencia','#8b5cf6']];
function ltPts(k){return (PL.lt||[]).filter(r=>r[k]!=null)}
const DS=[['5K','t5k',5000],['10K','t10k',10000],['Media','media',21097.5],['Maratón','maraton',42195]];
```

- Las listas se ordenan por fecha, igual que ahora. Hoy `sorted()` ordena listas por el primer campo (la fecha), y a igual fecha por el siguiente. En `pred` y `lt` no hay fechas repetidas (se agrupan por fecha); en `vo2` y en el peso lo comprobaré con los datos antes de cambiar, para no alterar el orden.
- **`ago()`** se usa con `vo2` y con `pred`: pasa a leer `r.fecha`, que tienen los dos.
- Dentro de `ltCard`, la variable `i` (índice 1, 2 o 3) pasa a ser la clave `k`. Las comparaciones `i===1` (ritmo) pasan a `k==='velocidad'`, etc.

## Riesgos y datos sensibles

- **Desestructuración que falla sin error** (lo que ocurrió en 0014): CA4 compara el Resumen ejecutando los dos `coach.py`, y CA3 las pestañas.
- **Orden distinto** si hay fechas repetidas: se comprueba antes (ver Diseño) y lo cubre CA5.
- **Datos de salud** (peso, VO2, FC): solo se manejan en local para comparar huellas. No aparecen valores concretos en la spec, el changelog ni el commit.

## Verificación

- Antes de cambiar nada: huellas de las 7 pestañas (quitando el envoltorio de tabla de `ui/mobile.js`, como en 0014), `dayPlan()`, `steps()`, fichas y Resumen; y copia de los cuatro bloques en el scratchpad.
- Después: huellas iguales (CA3); comparación de `coach.py` viejo y nuevo (CA4); bloques convertidos de vuelta iguales a la copia (CA5).
- CA2: `grep` de accesos `[0-9]` y desestructuraciones sobre esas variables.
- CA6: skill `verificar-dashboard`.

## Registro de cambios de la spec

- 2026-11-24 — creada (borrador).
- 2026-11-24 — aprobada, implementada y cerrada. CA1–CA8 y CA-cierre verificados. Durante la implementación, `LTS` guarda también el número de cada gráfica (`#lt1`–`#lt3`) para que el HTML no cambie.
