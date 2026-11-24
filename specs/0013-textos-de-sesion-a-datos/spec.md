# 0013 — Textos de las sesiones en `plan.json` (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-24
- **Tipo:** refactor
- **Resuelve:** 0006/B1 (sacar a datos los textos de sesión del front: `GYM`, `STR`, `RACE`, `ZARA` y los textos de `steps()`)
- **Afecta a:** `plan.json`, `build_dashboard.py` (`cargar_plan`, `steps()`, `openSession()`), `comprobar.py` (modo `plan`), skill `cambiar-plan`, regla `plan.md`, `ARQUITECTURA.md`, `CHANGELOG.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Desde la spec 0006, las fechas y sesiones del plan están en `plan.json`, pero **lo que dice cada sesión** sigue escrito dentro del JavaScript de `build_dashboard.py`:
- `STR` (fuerza en casa), `GYM` (rutinas A, B y L), `RACE` (estrategia de cada carrera) y `ZARA` (tabla km a km);
- unos 20 bloques de texto dentro de `steps()` (Pilates, cycling, actividad libre, activación, descanso, clases DIF…).

Para cambiar una frase de una rutina o la estrategia de una carrera hay que tocar código. Una comilla mal puesta deja el dashboard en blanco.

## Objetivo

Los textos fijos de las sesiones se editan en `plan.json`, como el resto del plan. El código solo decide **qué** texto toca cada día.

## Alcance

**Incluye:**
- Sección nueva `textos` en `plan.json`:
  - `fuerza_casa` ← `STR`;
  - `gimnasio` ← `GYM` (`A`, `B`, `L`);
  - `carreras` ← `RACE` (por nombre de carrera);
  - `zara_km` ← `ZARA`;
  - `sesiones` ← los bloques de `steps()` que son **enteramente fijos**, cada uno con un nombre: `end`, `px_zara`, `px`, `bk_dif`, `bk_cycling`, `hx_endurance`, `x_caminata`, `x`, `e_regenerativo`, `e_regenerativo_core`, `e_activacion_opcional`, `e_activacion`, `q_pendiente`, `hx_strong19`, `hx_gap`, `hx_up`, `descanso`.
- `steps()` y `openSession()` leen de `PL.textos`. Las condiciones (qué tipo de día, qué variante) se quedan en el código.
- Quitar una línea muerta de `steps()`: el caso «Pilates antes de Zara» está repetido y la segunda copia nunca se alcanza.
- `cargar_plan()` exige la sección `textos`; `comprobar.py plan` valida su forma (pares `[título, texto]`, triples de `zara_km`, rutinas `A`/`B`/`L`) y que existan todas las claves de `sesiones` que usa el código (leídas de `build_dashboard.py`, como ya hace con `COL`).
- Skill `cambiar-plan`, regla `plan.md`, `_info` de `plan.json`, `ARQUITECTURA.md` y `CHANGELOG.md`.

**No incluye:**
- Los textos **con datos dentro** (km del día, número de semana, tramos sacados de la columna de cuestas): rodaje (`e`), tirada larga (`l`), introducción del gimnasio, funcional suave y completo, «Esta semana» de fuerza. Necesitan plantillas con huecos; quedan en backlog.
- Las tarjetas fijas de la pestaña Plan («Ritmos de referencia», «Cuestas y bajadas»). Backlog.
- Los textos de `coach.py`.
- Cambiar ningún texto: se mueven tal cual.

## Criterios de aceptación

- [x] CA1 — `GYM`, `STR`, `RACE` y `ZARA` ya no existen en `build_dashboard.py`, y `steps()` no contiene ninguno de los bloques fijos del alcance.
- [x] CA2 — Para **todos los días del plan**, `steps()` devuelve exactamente lo mismo que antes (huella SHA-256 del JSON de todos los días).
- [x] CA3 — Para **una sesión sintética por cada rama** de `steps()` (incluidas las que hoy no usa ningún día), la salida es idéntica antes y después.
- [x] CA4 — La ficha de la carrera de Zara (`openSession`) muestra la misma tabla km a km (huella del HTML igual).
- [x] CA5 — `comprobar.py plan` pasa con el `plan.json` real y falla con un mensaje claro si falta una clave de `sesiones` que usa el código, si un paso no es `[texto, texto]` o si falta una rutina del gimnasio.
- [x] CA6 — El dashboard se genera y carga sin errores de consola, en escritorio y en móvil.
- [x] CA7 — Skill `cambiar-plan`, regla `plan.md`, `_info` y `ARQUITECTURA.md` explican la sección `textos`.
- [x] CA8 — `0006/B1` queda `hecho (spec 0013, Tn)`.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Diseño

```jsonc
// plan.json
"textos": {
  "fuerza_casa": [["Sentadilla búlgara", "3x8 por pierna…"], …],
  "gimnasio": {"A": [[…]], "B": [[…]], "L": [[…]]},
  "carreras": {"Zara": [[…]], "10K Alcobendas": [[…]], …},
  "zara_km": [["6:00", "6:00", "Castellana → …"], …],
  "sesiones": {"px": [["Pilates", "Tu clase habitual…"], …], "descanso": [[…]], …}
}
```

```js
// build_dashboard.py (JS)
const TX=PL.textos,TS=TX.sesiones;
if(p.t==='px')return TS.px;
if(p.t==='bk')return p.label.startsWith('DIF')?TS.bk_dif:TS.bk_cycling;
if(p.t==='e'&&p.label.startsWith('Rodaje regenerativo'))return [...TS.e_regenerativo,...(p.label.includes('Core')?TS.e_regenerativo_core:[])];
if(p.t==='gym'){const ex=TX.gimnasio[p.v].map(…);…}   // la introducción con datos se queda en el código
```

- Se usa siempre la forma `TS.nombre` (sin corchetes; `TS` y no `S` para no confundirse con otras variables `S` del código) para que `comprobar.py` pueda leer del código qué claves hacen falta con una expresión regular, como ya hace con `COL`.
- Se devuelven las listas de `PL.textos` tal cual. Ningún llamador las modifica (lo comprobaré al implementar; si alguno lo hiciera, se copian).
- `cargar_plan()` añade `"textos"` a las secciones obligatorias y lo pasa como `PL.textos`.
- **Descartado:** un fichero aparte `textos.json`. Haría falta otro bloque incrustado, otra carga y otra validación, y los textos son parte del plan, como `detalle`.

## Riesgos y datos sensibles

- **Cambiar un texto sin querer** al moverlo (una tilde, un guion largo «–», una flecha «→»): lo detectan CA2–CA4, que comparan la salida exacta. Los textos se pasarán con un script que lee las constantes del propio código, no a mano.
- **Ramas que hoy no usa ningún día** (por ejemplo `hx_gap`): las cubre CA3 con sesiones sintéticas.
- **Clave mal escrita en el código o en `plan.json`:** `TS.nombre` daría `undefined` y la ficha saldría vacía. Lo evita CA5.
- Sin datos personales: los textos son de entrenamiento y ya están en el código versionado.

## Verificación

- Antes de cambiar nada, en el navegador: huellas de `steps()` para todos los días, de las sesiones sintéticas y del HTML de la ficha de Zara. Se guardan en el scratchpad.
- Después: las mismas huellas deben coincidir (CA2–CA4).
- CA1: `grep` de `const (GYM|STR|RACE|ZARA)` y de frases de los bloques en `build_dashboard.py`.
- CA5: `comprobar.py plan` con el real y con copias rotas.
- CA6: skill `verificar-dashboard`, en escritorio y en móvil.

## Registro de cambios de la spec

- 2026-11-24 — creada (borrador).
- 2026-11-24 — aprobada. En el diseño, `S.nombre` pasa a `TS.nombre` para no chocar con otras variables `S`. Implementada y cerrada: CA1–CA8 y CA-cierre verificados (huellas iguales en 154 días, 858 sesiones inventadas y la ficha de Zara; seis copias rotas detectadas; escritorio y móvil sin errores).
