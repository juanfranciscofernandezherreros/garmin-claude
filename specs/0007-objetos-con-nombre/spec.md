# 0007 — Recuperación y pasos como objetos con nombre (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-24
- **Tipo:** refactor
- **Resuelve:** 0003/B5, en parte (`PL.health` y `PL.stats`). El resto de listas queda en el backlog de esta spec.
- **Afecta a:** `build_dashboard.py`, `coach.py`, `ARQUITECTURA.md` (§4.1, §5), regla `plan.md`, skill `revision-semanal`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Los datos de recuperación (`PL.health`, 15 columnas) y de pasos y calorías (`PL.stats`, 5 columnas) son listas que se leen por posición: `h[11]` es la Body Battery al despertar, `r[3]` las calorías totales. Añadir o reordenar una columna rompe lecturas en la pestaña Hoy, en Nutrición, en la Agenda y en `coach.py` sin ningún aviso.

## Objetivo

Cada fila de recuperación y de pasos es un objeto con nombres (`h.bb_despertar`, `s.kcal`). El dashboard y el Resumen muestran exactamente lo mismo que antes.

## Alcance

**Incluye:**
- `PL.health` → objetos con: `fecha`, `sueno_h`, `sueno_pts`, `profundo_h`, `rem_h`, `vfc`, `vfc_7d`, `vfc_estado`, `vfc_baja`, `vfc_alta`, `fc_reposo`, `bb_despertar`, `bb_max`, `bb_min`, `estres`.
- `PL.stats` → objetos con: `fecha`, `pasos`, `objetivo`, `kcal`, `kcal_activas`.
- Cambiar **todas** las lecturas por posición de esas dos listas, en el JavaScript de `build_dashboard.py` y en `coach.py`.
- Actualizar la tabla de §4.1 de `ARQUITECTURA.md` y las referencias en la regla `plan.md` y el skill `revision-semanal`.
- Marcar `0003/B5` según avancen las tareas.

**No incluye:**
- `semanas` y `carreras`: viven en `plan.json`, que el usuario edita a mano. Cambiar su formato se decide aparte (backlog B1).
- `PL.pred`, `PL.lt`, `PL.vo2` y `weight.series`: listas de 2 a 5 columnas, menos frágiles (backlog B2).
- Cambiar ningún cálculo ni ningún texto.

## Criterios de aceptación

- [x] CA1 — En el HTML generado, cada fila de `PL.health` y `PL.stats` es un objeto con los nombres de la lista de alcance.
- [x] CA2 — No queda ninguna lectura por posición de filas de `health` o `stats` en `build_dashboard.py` ni en `coach.py` (revisión del código y búsqueda).
- [x] CA3 — El texto visible de **cada pestaña** (Hoy, Resumen, Agenda, Rendimiento, Entrenamientos, Plan, Nutrición) es idéntico antes y después, comparado por huella en el navegador.
- [x] CA4 — La salida de `coach()` es idéntica antes y después.
- [x] CA5 — `comprobar.py dashboard` pasa y no hay errores de consola, también con «Ver 30 días más» en la Agenda y las gráficas de la pestaña Hoy.
- [x] CA6 — `ARQUITECTURA.md` §4.1, la regla `plan.md` y el skill `revision-semanal` describen los nombres nuevos.
- [x] CA7 — `0003/B5` queda con su estado correcto en el backlog de 0003.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Diseño

- **Origen de los datos:** en `build_dashboard.py`, `HEALTH.append([...])` y `STATS.append([...])` pasan a `dict` con los nombres de arriba. Los valores no cambian.
- **Lecturas:** se buscan con `Grep` todos los usos de `PL.health`, `PL.stats` y de las variables que reciben sus filas, y se sustituye cada índice por su nombre.
- **Comparación (CA3, CA4):** antes de tocar nada se guarda la huella SHA-256 del `innerText` de cada pestaña y del contenido de la Agenda con 60 días, y la salida de `coach()`. Después se compara.
- **Estado de 0003/B5:** como esta spec solo resuelve una parte, `0003/B5` pasa a `en curso (spec 0007, Tn)` y, al cerrar, se **parte**: queda como `hecho (spec 0007, Tn)` para `health` y `stats`, y lo que falta se anota en el backlog de 0007 (B1 y B2) con referencia a `0003/B5`.

## Riesgos y datos sensibles

- **Una lectura olvidada** daría `undefined` en vez de error: el texto mostraría «undefined» o un hueco. Lo cubre CA3 (el texto de cada pestaña tiene que ser idéntico).
- **Tamaño del HTML:** los nombres se repiten en cada fila (unas 180 filas). Aumenta unos KB. Se anota el tamaño antes y después.
- Ningún dato personal nuevo.

## Verificación

- CA1: lectura del JSON `pj` del HTML generado.
- CA2: `Grep` de `h[`, `r[`, `s[`, `hh[` y similares en las funciones afectadas.
- CA3, CA5: navegador, huellas por pestaña y consola.
- CA4: comparación de `coach` en el `PL` generado.

## Registro de cambios de la spec

- 2026-11-24 — creada (borrador).
- 2026-11-24 — aprobada e implementada: 123 lecturas cambiadas en JavaScript y 15 en `coach.py`.
- 2026-11-24 — cerrada. CA1–CA7 y CA-cierre verificados: las 11 huellas de HTML y la salida de `coach()` son idénticas a la referencia.
