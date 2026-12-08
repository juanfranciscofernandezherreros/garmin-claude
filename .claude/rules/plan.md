---
paths:
  - "backend/app/cli/plan.py"
  - "ui/plan.js"
---

# Reglas para el plan de entrenamiento

Los **datos** del plan viven en la base local, tabla `garmin.plan` (spec 0040), y se leen y escriben solo con `backend/app/cli/plan.py`. No hay `plan.json`. La **semana tipo** (qué toca cada día según la semana) es lógica y sigue en `dayPlan()` de `ui/plan.js` (y su traslado en `backend/app/domain/calculations/`).

| Sección del plan | Qué es | Formato |
|---|---|---|
| `carreras` | Carreras del plan | `{"fecha": "AAAA-MM-DD", "nombre", "distancia", "provisional": 1/0}` |
| `semanas` | Una por semana | `{"n", "lunes", "fase", "km", "larga" (tirada larga, km), "clave" (sesión clave), "cuestas" (cuestas/fuerza), "carrera", "calidad"? (km de la sesión del miércoles, spec 0048)}` |
| `detalle` | Pasos de la sesión de calidad de cada semana | `"nº": [[paso, texto], ...]` |
| `dias` | Sesión concreta de una fecha; sustituye a la de la semana tipo | `"AAAA-MM-DD": {nota?, t, label, km, w, st?, fv?}` |
| `textos` | Lo que dice cada sesión (spec 0013): rutinas de fuerza y gimnasio, estrategia de cada carrera, km a km de Zara y bloques fijos de la ficha «Qué hacer». También las tarjetas fijas de la pestaña Plan (spec 0018): `ritmos`, `ritmos_nota` y `claves` | `fuerza_casa`/`gimnasio.A·B·L`: `[[ejercicio, series], …]` · `carreras`: `{nombre: [[título, texto], …]}` · `zara_km`: `[[ritmo, acumulado, tramo], …]` · `sesiones`: `{nombre: [[título, texto], …]}` |

Las claves de `textos.sesiones` las usa `steps()` como `TS.nombre`; no las renombres sin cambiar el código. `comprobar.py plan` avisa si falta alguna. Los textos con datos dentro son **plantillas** (spec 0019): `{km}`, `{rutina}`, `{lite}`, `{rectas}`, `{m}`, `{porque}`, `{clase}`, `{cuestas}` y `{label}` se rellenan desde `steps()`, igual que `{manana}`, `{miercoles}`, `{jueves}` y `{sabado}`, que ponen la sesión real de ese día según el calendario (spec 0056: no escribas a mano lo que toca otro día; usa el hueco), y las frases cortas que se insertan están en `textos.frases` (`TF.nombre`). Puedes cambiar el texto alrededor de un hueco, pero no el nombre del hueco: `comprobar.py plan` rechaza los desconocidos.

## Objetivo, bloques y semana tipo (spec 0063)

`textos.objetivo` (`media`, `peso_kg`, `revision`, `texto`, `peso_plazo`, `peso_ritmo`, `retiradas`), `textos.bloques` y `textos.sin_deficit` (listas con `desde`, `hasta` y `nombre`/`texto` o `motivo`) y `textos.semana_tipo`. En cualquier texto del plan, `{objetivo_media}`, `{ritmo_media}`, `{peso_meta}` y `{peso_limite}` se rellenan solos (`plan_bd.resolver()`). Las semanas sin déficit salen de `carreras`. Tras cambiar el plan, sigue la regla `coherencia.md`.

`textos.articulos` (spec 0065, opcional) son los artículos de la pestaña Artículos: `id`, `titulo`, `fecha`, `resumen` y `bloques` (`apartado`/`parrafo` con `texto`; `lista` con `elementos`; `tabla` con `cabecera` y `filas`; `fechas` con `titulo`, `buscar` y `desde`). Un artículo nuevo se añade ahí con `backend/app/cli/plan.py`, sin tocar código.

## Cuando el usuario cuente una sesión

Si dice qué sesión hace un día (p. ej. «hoy toca Strong + Spinning»), **no basta con aconsejarle en el chat**: hay que reflejarlo en el dashboard.

1. Cambio puntual: guarda la fecha en `dias` con `backend/app/cli/plan.py poner`. Si ya existe, se actualiza.
2. Cambio de semana: `semanas` y `detalle`.
3. Añade en `st` los consejos del entrenador para esa sesión. `nota` es un comentario interno que no se muestra.
4. Mira antes lo que hay con `backend/app/cli/plan.py ver dias AAAA-MM-DD`, guarda la entrada desde un fichero temporal fuera del proyecto (`backend/app/cli/plan.py poner dias AAAA-MM-DD fichero.json`; claves: `semanas` su `n`, `carreras` «fecha nombre», `detalle` n.º de semana, `textos` la parte entera) y regenera con el skill `dashboard-al-dia` (solo generación). Anótalo en `CHANGELOG.md` como «sin spec». Antes de generar, `comprobar.py plan` valida el formato (spec 0010); con errores la generación se para y dice sección, entrada y motivo. Los tipos de día válidos son las claves de `COL` en `build_dashboard.py`; las variantes `fv` válidas están en `VARIANTES_FV` de `comprobar.py` (si añades una en el código, añádela también ahí).

## Formato

- Cada entrada es JSON estricto: comillas dobles, sin comas finales, sin comentarios (usa `nota`).
- `backend/app/cli/plan.py` valida el plan entero antes de escribir; con errores no escribe nada. No escribas en `garmin.plan` con SQL directo: te saltas la validación.
- El valor anterior de cada fila cambiada o borrada queda en `garmin.plan_historial`.
- No hay copia local del plan (spec 0041): sin conexión no se puede leer ni cambiar.
- Fechas siempre `AAAA-MM-DD`.
- Ritmos en `min:seg /km`, con el mismo formato que el resto del plan.
- Si el día tiene carrera, `t:"r"` y la distancia en `km`.
- `km` debe ser un número para que cuente en el total semanal.
- Las claves de `detalle` son números de semana escritos como texto (`"3"`).

## Índices posicionales

- `PL.health` y `PL.stats` son objetos con nombre (`h.bb_despertar`, `s.kcal`; spec 0007). No vuelvas a leerlos por posición. Los nombres están en `ARQUITECTURA.md` §4.1.
- `semanas` y `carreras` son objetos con nombre (spec 0014): en el JS `w.lunes`, `r.fecha`; en `resumen.py` `w["km"]`, `r["nombre"]`. No vuelvas a escribirlas como listas: `comprobar.py plan` lo rechaza. Si añades un campo, añádelo también a `comprobar.py` (si no, da aviso de campo desconocido) y a `ARQUITECTURA.md` §4.1.
- Ojo con desestructurar un objeto como si fuera una lista: en Python, `a, b = semana` coge los **nombres** de los campos sin dar error. Usa siempre la clave.
- `PL.lt`, `PL.vo2`, `PL.pred` y `PL.weight.series` también son objetos (spec 0015). Ya no queda ningún dato de `PL` leído por posición: un dato nuevo se añade con nombres.

## Fechas fijas

- Las entradas de `dias` tienen fechas fijas. Revísalas al cambiar de semana.
- No toques sesiones ya completadas. Si el usuario corrigió algo después, eso es un dato de la Agenda, no del plan.

## Funciones duplicadas

- No declares dos veces la misma función o constante en el `<script>` del HTML. `comprobar.py dashboard` lo detecta al generar.
