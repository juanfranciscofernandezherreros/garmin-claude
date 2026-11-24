# 0019 — Plantillas para los textos de sesión con datos (SDD)

- **Estado:** cerrada (aprobada de antemano por el usuario junto con todo el backlog pendiente, 24/11)
- **Fecha:** 2026-11-24
- **Tipo:** refactor
- **Resuelve:** 0013/B1 (plantillas con huecos para los textos de sesión que llevan datos)
- **Afecta a:** `plan.json` (`textos.sesiones` y `textos.frases`), `build_dashboard.py` (`steps()`), `comprobar.py` (modo `plan`), regla `plan.md`, skill `cambiar-plan`, `ARQUITECTURA.md`, `CHANGELOG.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Tras la spec 0013, `steps()` todavía escribe en el código los textos que llevan datos dentro:
- rodaje (km del día);
- tirada larga (km, bloque a ritmo de media, desnivel);
- introducción y cierre del gimnasio (rutina A/B, semana ligera);
- funcional suave y completo (semana de descarga, nombre de la clase DIF);
- «Esta semana» de fuerza;
- y los textos de reserva de calidad y carrera.

## Objetivo

Todo lo que dice el plan está en `plan.json`. El código solo decide qué plantilla toca y con qué datos la rellena.

## Alcance

**Incluye:**
- **Plantillas en `textos.sesiones`**, con huecos `{nombre}`: `gym_L`, `gym_intro`, `gym_alarma`, `e_rodaje`, `e_rectas`, `e_fuerza`, `e_funcional`, `l_tirada`, `l_bloque`, `l_ondulado`, `l_bajadas`, `l_hidratacion`, `hx_soft`, `hx_full`, `str_semana`, `q_sin_detalle` y `r_otra`.
- **Frases cortas** que se insertan en una plantilla, en `textos.frases`: `gym_lite`, `rectas_defecto`, `hx_soft_descarga`, `hx_soft_carrera`, `hx_full_dif` y `hx_full`.
- **En el JS:**
  - `TPL(TS.nombre, {hueco: valor})` rellena una plantilla;
  - `FR(TF.nombre, {…})` rellena una frase;
  - `TF = TX.frases`.
  - Las condiciones se quedan en el código: qué semanas, qué etiqueta, qué expresión regular sobre la columna de cuestas.
- **`comprobar.py plan`:**
  - `frases` es obligatoria;
  - cada `TS.x` y cada `TF.x` que use el código existe;
  - los huecos de plantillas y frases están en una lista conocida (`km`, `rutina`, `lite`, `rectas`, `m`, `porque`, `clase`, `cuestas`, `label`).
- Regla `plan.md`, skill `cambiar-plan`, `_info`, `ARQUITECTURA.md` y `CHANGELOG.md`.

**No incluye:**
- Las condiciones (números de semana, palabras de la etiqueta): siguen en el código.
- Cambiar ningún texto.

## Criterios de aceptación

- [x] CA1 — `steps()` no contiene textos de sesión: solo condiciones, `TS.x`, `TF.x` y los nombres de los huecos.
- [x] CA2 — Huella igual antes y después de `steps()` en los 154 días y en 1.050 sesiones inventadas: una por rama, en cada semana del plan y en tres semanas extra que activan cuestas, bloque a ritmo de media y bajadas.
- [x] CA3 — `comprobar.py plan` pasa con el real y falla si falta una plantilla o una frase que usa el código, o si una plantilla tiene un hueco desconocido.
- [x] CA4 — `comprobar.py navegador` pasa, y huellas iguales de las 7 pestañas.
- [x] CA5 — Regla, skill, `_info` y `ARQUITECTURA.md` explican las plantillas y los huecos.
- [x] CA6 — `0013/B1` queda `hecho (spec 0019, Tn)`.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Diseño

```js
const TF=TX.frases,
      FR=(f,v={})=>f.replace(/\{(\w+)\}/g,(m,k)=>k in v?String(v[k]):m),
      TPL=(ps,v={})=>ps.map(([a,b])=>[a,FR(b,v)]);
if(p.t==='e'){const s=TPL(TS.e_rodaje,{km:p.km});
  if(p.label.includes('rectas'))s.push(...TPL(TS.e_rectas,{rectas:(hill.match(/Mar: ([^.]+)/)||[])[1]||TF.rectas_defecto}));
```

- Los huecos que no reciben valor se dejan tal cual (`{x}`). Así se ve el fallo en pantalla, y `comprobar.py` limita los nombres posibles.
- Los textos se pasan con un script que comprueba que cada uno está, literal, en el código actual antes de quitarlo.

## Riesgos y datos sensibles

- Un texto o un espacio distinto al moverlo: lo detecta CA2 con la salida exacta.
- Un hueco mal escrito: lo detecta CA3.
- Sin datos personales.

## Verificación

- CA2: huellas en el navegador antes y después (mismo script con las sesiones inventadas).
- CA3: copias rotas de `plan.json`.
- CA4: `comprobar.py navegador` y huellas de pestañas.

## Registro de cambios de la spec

- 2026-11-24 — creada y aprobada (aprobación previa del usuario para todo el backlog pendiente).
- 2026-11-24 — implementada y cerrada. CA1–CA6 y CA-cierre verificados.
