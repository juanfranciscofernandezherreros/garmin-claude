# Especificación: CLAUDE.md corto como memoria técnica

**Carpeta**: `specs/0079-claude-md-corto/`

**Creada**: 2026-12-06

**Estado**: cerrada

**Petición**: el usuario pide que `CLAUDE.md` sea la memoria técnica de Claude en todas las sesiones, que **quepa en una pantalla** e incluya: (1) qué es la app en una frase; (2) el stack: tecnologías activas y decisiones técnicas vigentes (de los `plan.md` de `specs/`); (3) cómo se arranca y se prueba en local; (4) las convenciones; (5) una última línea: «Las reglas de producto viven en .specify/memory/constitution.md y el estado del producto en specs/README.md». Visto el borrador y los tres choques (contenido que sale, quién manda, estado del producto), dice: «si, quiero lo de ese prompt así que cámbialo».

**Decisiones** (del usuario, 2026-12-06):

| Choque | Decisión |
|---|---|
| El `CLAUDE.md` actual (92 líneas) tiene contenido que no cabe en una pantalla | Se sustituye por el corto; lo que sale se conserva en la constitución, `ARQUITECTURA.md` o las reglas, para no perder nada |
| La última línea invierte quién manda | Las reglas de producto viven en la constitución: si no coincide con `CLAUDE.md`, manda la constitución; las reglas de `.claude/rules/` la desarrollan. Constitución 2.0.0 (cambia el gobierno) |
| `specs/README.md` no tiene el estado del producto | Se le añade una sección «Estado del producto» |

**Qué aporta a la media**: nada directamente. Mantenimiento: instrucciones más cortas para Claude en cada sesión.

## Escenarios de uso y pruebas *(obligatorio)*

### Historia 1 - Memoria técnica de una pantalla (Prioridad: P1)

Al empezar una sesión, Claude lee un `CLAUDE.md` corto con qué es la app, el stack, cómo se arranca y se prueba, las convenciones y dónde están las reglas y el estado.

**Prueba independiente**: `CLAUDE.md` tiene las cinco partes, la última línea literal y cabe en una pantalla.

**Escenarios de aceptación**:

1. **Dado** el `CLAUDE.md` nuevo, **cuando** se lee, **entonces** tiene las partes (1)–(4) y termina con la línea pedida, literal.

---

### Historia 2 - No se pierde nada (Prioridad: P1)

Lo que el `CLAUDE.md` antiguo decía y el nuevo no (objetivo de la temporada y cómo se valoran las sesiones, lo que no se toca sin preguntar, no sincronizar si solo se pide ver el dashboard, los ficheros clave, la tabla de reglas) sigue escrito en otro sitio que Claude lee.

**Prueba independiente**: cada punto del `CLAUDE.md` antiguo tiene su sitio nuevo (tabla del plan).

**Escenarios de aceptación**:

1. **Dado** un punto del `CLAUDE.md` antiguo, **cuando** se busca, **entonces** está en la constitución, una regla, `ARQUITECTURA.md` o el nuevo `CLAUDE.md`.

---

### Historia 3 - Un solo sitio que manda (Prioridad: P1)

Constitución, `CLAUDE.md`, `sdd.md` y `specs/README.md` dicen lo mismo sobre quién manda: la constitución tiene las reglas de producto; `CLAUDE.md` es la memoria técnica; `.claude/rules/` las desarrolla.

**Prueba independiente**: ninguna frase sigue diciendo que mandan `CLAUDE.md` y las reglas sobre la constitución.

## Requisitos *(obligatorio)*

### Requisitos funcionales

- **FR-001**: `CLAUDE.md` DEBE tener como mucho 40 líneas y las partes (1) a (5), con la última línea literal.
- **FR-002**: El stack DEBE salir del código, de `ARQUITECTURA.md` y de los `plan.md` de `specs/` (solo los hay en 0077 y 0078).
- **FR-003**: Cada punto del `CLAUDE.md` antiguo que no esté en el nuevo DEBE quedar en la constitución, una regla o `ARQUITECTURA.md`.
- **FR-004**: La constitución DEBE pasar a 2.0.0: es la fuente de las reglas de producto y manda si no coincide con `CLAUDE.md`; `.claude/rules/` la desarrolla. `sdd.md`, `specs/README.md` y la documentación DEBEN decir lo mismo.
- **FR-005**: `specs/README.md` DEBE tener una sección «Estado del producto»: qué hace hoy, specs en curso y pendientes abiertos.
- **FR-006**: El cambio NO DEBE tocar código ni el comportamiento del dashboard ni de las apps.

## Criterios de éxito *(obligatorio)*

- **SC-001**: `CLAUDE.md` ≤ 40 líneas, con las 5 partes y la última línea literal.
- **SC-002**: 0 puntos del `CLAUDE.md` antiguo sin sitio (tabla de `plan.md`).
- **SC-003**: 0 frases que digan que `CLAUDE.md` manda sobre la constitución; constitución 2.0.0.
- **SC-004**: `comprobar.py specs` en OK, `git diff main` sin código y generación sin sincronizar en OK.

## Supuestos

- Las reglas de `.claude/rules/` se cargan solas (siempre o por fichero): `CLAUDE.md` ya no necesita su tabla; la tabla pasa a `ARQUITECTURA.md`.
- «Cabe en una pantalla» = 40 líneas como mucho.

## Datos sensibles *(obligatorio)*

- No toca datos personales.

## Pendientes fuera de alcance

| ID | Pendiente | Origen | Prioridad | Estado |
|---|---|---|---|---|
| P1 | Que `comprobar.py` avise si `CLAUDE.md` pasa de 40 líneas | Diseño de la spec 0079 | baja | pendiente |

## Registro de cambios de la spec

- 2026-12-06 — creada con `/speckit-specify` en la rama `docs/0079-claude-md-corto`, después de enseñar al usuario el borrador de `CLAUDE.md` y los tres choques.
- 2026-12-06 — aprobada por el usuario con el borrador («si, quiero lo de ese prompt así que cámbialo»); el plan es aplicar ese borrador y reubicar lo que sale.
- 2026-12-06 — implementada en `docs/0079-claude-md-corto` con commits por fase, verificada y cerrada. P1 sigue `pendiente`; no resuelve pendientes de otras specs. T011: resumen enseñado y autorización pedida.
