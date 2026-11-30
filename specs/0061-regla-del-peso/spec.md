# 0061 — Regla para apuntar el peso y la báscula (SDD)

- **Estado:** cerrada
- **Fecha:** 2026-11-30
- **Tipo:** documentación
- **Afecta a:** `.claude/rules/peso.md` (nueva), `CLAUDE.md`, `ARQUITECTURA.md`, `docs/fuente/reglas.json`, `docs/generar.py`, documentación
- **Backlog:** [backlog.md](backlog.md)
- **Tareas:** [tareas.md](tareas.md)

## Problema o necesidad

Cuando el usuario dice su peso o pasa los datos de la báscula, no hay una forma fija de apuntarlo: cada vez hay que explicarlo y el resultado puede variar.

## Objetivo

Que un peso o una medición de la báscula se apunte siempre igual, con el mismo comando, la misma comprobación y el mismo cierre, sin que el usuario tenga que explicarlo.

## Alcance

**Incluye:**
- Regla nueva `.claude/rules/peso.md`, que se aplica siempre: cuándo se usa, cómo se guarda (`datos_bd.py bascula`), qué se enseña antes de guardar, qué se hace después y qué no se escribe nunca.
- Regla en la tabla de `CLAUDE.md`, en `ARQUITECTURA.md` y en la ingeniería inversa.

**No incluye:**
- Cambios en `datos_bd.py`, en la tabla `bascula` o en la pestaña Peso.

## Criterios de aceptación

- [x] CA1 — `.claude/rules/peso.md` existe, se aplica siempre (sin `paths:`) y fija: comando `datos_bd.py bascula`, fecha de hoy por defecto, campos y decimales, lectura enseñada antes de guardar, pregunta ante cambios grandes, regeneración sin sincronizar y privacidad de los valores.
- [x] CA2 — La regla aparece en la tabla de `CLAUDE.md`, en `ARQUITECTURA.md` y en `docs/fuente/reglas.json`; `docs/ingenieria-inversa.html` regenerado y `comprobar.py reglas`, `docs` y `specs` en OK.
- [x] CA-cierre — Backlog revisado: el estado de cada ítem de `backlog.md` es correcto y está su «Revisión al cierre». Los ítems de otras specs que resolvió esta spec están marcados `hecho` en su backlog de origen. (Fijo en todas las specs.)

## Diseño

Regla sin cabecera `paths:`, como `privacidad.md` y `sdd.md`, para que se cargue siempre: un peso puede llegar en cualquier conversación, no al tocar un fichero. Usa el comando ya existente de la spec 0060, que guarda también el pesaje a mano. La prueba de la spec 0001 en `docs/generar.py` contaba exactamente 7 reglas; pasa a «al menos 7», porque ya había 8 y ahora 9.

## Riesgos y datos sensibles

Datos de salud: la regla prohíbe escribir los valores en commits, specs, changelog o servicios externos. El registro dice solo que se apuntó una medición.

## Verificación

- CA1: lectura de la regla y `comprobar.py reglas`.
- CA2: `python docs/generar.py` y `comprobar.py specs`.

## Registro de cambios de la spec

- 2026-11-30 — creada y aprobada por el usuario en el chat («aplica el cambio»).
- 2026-11-30 — cerrada.
