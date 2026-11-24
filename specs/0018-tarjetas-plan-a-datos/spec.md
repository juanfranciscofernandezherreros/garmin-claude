# 0018 — Tarjetas fijas de la pestaña Plan en `plan.json` (SDD)

- **Estado:** cerrada (aprobada de antemano por el usuario junto con todo el backlog pendiente, 24/11)
- **Fecha:** 2026-11-24
- **Tipo:** refactor
- **Resuelve:** 0013/B2 (pasar a `plan.json → textos` las tarjetas fijas de la pestaña Plan)
- **Afecta a:** `plan.json`, `build_dashboard.py` (`renderPl`), `comprobar.py` (modo `plan`), regla `plan.md`, skill `cambiar-plan`, `ARQUITECTURA.md`, `CHANGELOG.md`
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

La pestaña Plan tiene dos tarjetas con texto escrito dentro del JavaScript:
- «Ritmos de referencia»: 4 ritmos (rodaje fácil, larga suave, umbral, ritmo de media) y una nota;
- «Cuestas y bajadas: cómo y por qué»: 9 bloques (series del club, cuestas, bajadas, fuerza, objetivos, carga, semana tipo, funcional, largas).

Para ajustar un ritmo (por ejemplo, el de la media tras una carrera) hay que tocar código.

## Objetivo

Esos textos se editan en `plan.json → textos`, como el resto de textos del plan desde la spec 0013.

## Alcance

**Incluye:**
- `textos.ritmos`: `[[nombre, ritmo], …]`; `textos.ritmos_nota`: texto del subtítulo; `textos.claves`: `[[título, texto], …]` (los 9 bloques).
- `renderPl()` los lee de `TX`. Los títulos de las tarjetas siguen en el código.
- `comprobar.py plan`: las tres claves son obligatorias y tienen su forma.
- Regla `plan.md`, skill `cambiar-plan`, `_info` de `plan.json`, `ARQUITECTURA.md` y `CHANGELOG.md`.

**No incluye:**
- Las fases del plan (`PHASES`) ni la tarjeta «Para qué es este plan»: llevan fechas y lógica (semana actual).
- Cambiar ningún texto.

## Criterios de aceptación

- [x] CA1 — Los textos se mueven exactos (sacados ejecutando el literal del código con Node) y ya no están en `build_dashboard.py`.
- [x] CA2 — Huellas iguales de las 7 pestañas antes y después.
- [x] CA3 — `comprobar.py plan` pasa con el real y falla si falta una de las tres claves o tiene mala forma.
- [x] CA4 — `comprobar.py navegador` pasa.
- [x] CA5 — Regla, skill, `_info` y `ARQUITECTURA.md` lo explican.
- [x] CA6 — `0013/B2` queda `hecho (spec 0018, Tn)`.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen.

## Diseño

```js
`…<h2>Ritmos de referencia <small …>· ${TX.ritmos_nota}</small></h2><div class="kp">${TX.ritmos.map(…)}`
`…<h2>Cuestas y bajadas: cómo y por qué</h2>…${TX.claves.map(…)}`
```

## Riesgos y datos sensibles

- Cambiar un texto al moverlo: lo cubre CA2 (huella exacta del HTML).
- El bloque «Objetivos realistas» menciona un objetivo de peso. Ya está versionado hoy en el código; moverlo a `plan.json` no lo expone más. No se copia en la spec ni en el changelog.

## Verificación

- CA1: extracción con Node y `grep` en el código.
- CA2: huellas en el navegador (con el envoltorio de tablas de `ui/mobile.js` quitado).
- CA3: `comprobar.py plan` con copias rotas.
- CA4: `comprobar.py navegador`.

## Registro de cambios de la spec

- 2026-11-24 — creada y aprobada (aprobación previa del usuario para todo el backlog pendiente).
- 2026-11-24 — implementada y cerrada. CA1–CA6 y CA-cierre verificados.
