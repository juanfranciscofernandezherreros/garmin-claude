---

description: "Tareas de la spec 0077: la comprobación de reglas no mira las copias de trabajo"
---

# Tareas: La comprobación de reglas no mira las copias de trabajo

**Entrada**: documentos de diseño de `specs/0077-reglas-sin-worktrees/` ([plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [quickstart.md](quickstart.md))

**Requisitos previos**: plan.md y spec.md aprobados (2026-12-06)

**Pruebas**: las del [quickstart.md](quickstart.md), con carpetas temporales; no se añaden pruebas fijas a `comprobar.py` (la spec no las pide).

**Organización**: por historia de usuario. Se marcan `[X]` solo después de verificarlas.

## Formato: `[ID] [P?] [Historia] Descripción`

- **[P]**: se puede hacer en paralelo (otros ficheros, sin dependencias)
- **[Historia]**: US1 (comprobar desde la carpeta principal), US2 (seguir detectando lo que falta)

---

## Fase 1: Preparación

No hace falta: no hay dependencias ni estructura nuevas.

---

## Fase 2: Base (bloquea el resto)

**Objetivo**: que `comprobar.py specs` no falle con esta misma spec mientras está a medias (FR-006).

- [X] T001 En `specs()` de `comprobar.py`, no listar los ficheros que faltan en una spec de Spec Kit que no esté cerrada (siguen exigiéndose al cerrarla con «cerrada sin …»), según la decisión 5 de `research.md`
- [X] T002 Verificar SC-005 con una carpeta `specs` temporal: `0001-a/` con `spec.md` (`**Estado**: en curso`) y `plan.md` da 0 errores; con `**Estado**: cerrada`, 1 («cerrada sin tasks.md») — paso 2b de `quickstart.md`

**Punto de control**: `comprobar.py specs` en esta copia de trabajo sale en OK con la spec 0077 en curso

---

## Fase 3: Historia 1 - Comprobar desde la carpeta principal (Prioridad: P1) 🎯 Mínimo viable

**Objetivo**: la comprobación de reglas deja fuera `.claude/worktrees/` (FR-001, FR-003, FR-005).

**Prueba independiente**: una carpeta de proyecto temporal con una copia de trabajo falsa, y la carpeta principal real con sus copias, salen en OK.

- [X] T003 [US1] En `_ficheros()` de `comprobar.py`, saltar las rutas cuyas dos primeras partes sean `.claude` y `worktrees`, junto a las demás exclusiones y con comentario de la spec 0077 (decisión 1 de `research.md`)
- [X] T004 [US1] Verificar SC-001 en una carpeta temporal (paso 1 de `quickstart.md`): con `.claude/worktrees/copia-falsa/` con un `.py` y un `.bat`, `comprobar.reglas()` da errores con el código de antes (`git show HEAD:comprobar.py`) y OK con el nuevo, con el mismo número de ficheros `.py`/`.bat` que sin la copia falsa y sin el aviso de «patrón que no coincide» por culpa de la copia (FR-003)
- [X] T005 [US1] Verificar SC-001 y SC-003 en la carpeta principal real, sin pasar a main (paso 1b de `quickstart.md`): desde esta copia, `comprobar.reglas(r"C:\Develop\garmin-claude")` y `comprobar.specs(r"C:\Develop\garmin-claude\specs")` con el código nuevo dan `reglas: OK` y `specs: OK` con sus copias reales en `.claude/worktrees/` (solo leen; no cambian nada)

**Punto de control**: la historia 1 funciona sola

---

## Fase 4: Historia 2 - Seguir detectando lo que falta (Prioridad: P1)

**Objetivo**: la exclusión no apaga la comprobación (FR-002, FR-004).

**Prueba independiente**: un `.py` sin regla en la raíz provoca exactamente 1 error.

- [X] T006 [US2] Verificar SC-002 en la carpeta temporal de T004 (paso 2 de `quickstart.md`): `nuevo_sin_regla.py` en la raíz da exactamente 1 error, un `.bat` sin regla también, y al quitarlos 0
- [X] T007 [US2] Verificar FR-004 (paso 3 de `quickstart.md`): `comprobar.py specs` desde esta copia de trabajo con `specs`, `reglas` y `docs` en OK, y el mismo número de ficheros `.py`/`.bat` que `comprobar.reglas()` sobre la carpeta principal real en T005 (las dos están en el mismo commit de main, salvo los ficheros de esta spec, que no son `.py` ni `.bat` nuevos)

**Punto de control**: las historias 1 y 2 se cumplen

---

## Fase 5: Specs cerradas en la documentación (FR-007, añadida tras implementar)

**Objetivo**: `docs` reconoce las specs cerradas de los dos formatos.

- [X] T016 En `docs()` de `comprobar.py`, decidir si una spec está cerrada con `_estado_spec()` (como `specs()`) en vez del regex que solo reconoce `**Estado:** cerrada`
- [X] T017 Verificar SC-006: con la spec cerrada, `docs` cuenta las mismas specs cerradas que `specs`; con una copia de `docs/ingenieria-inversa.html` sin `<b>0077</b>` en el historial, `comprobar.docs(<copia>)` da el error «la spec 0077 no está en el historial»

---

## Fase N: Registro y cierre (fija)

**Objetivo**: proceso SDD y coherencia (reglas `sdd.md` y `coherencia.md`)

- [X] T008 `comprobar.py specs` (con `reglas` y `docs`) en OK; `coherencia` no aplica (no cambia el plan ni la interfaz)
- [X] T009 Regenerar con `build_dashboard.py`, **sin sincronizar Garmin**, con todo en OK (SC-004)
- [X] T010 Navegador: el cambio no toca la interfaz; basta `navegador: OK` de la generación de T009
- [X] T011 `ARQUITECTURA.md`: en la fila de `comprobar.py`, que `reglas` deja fuera `.claude/worktrees/`, que `specs` solo exige `plan.md` y `tasks.md` al cerrar y que `docs` reconoce los dos formatos de estado
- [X] T012 `CHANGELOG.md`: entrada de la spec 0077 con ficheros y verificación
- [X] T013 `docs/criterios.md` (SC-001 a SC-006 con veredicto y prueba), `docs/fuente/historial.json` y `python docs/generar.py`; `comprobar.py specs` y `docs` en OK
- [X] T014 Pendientes fuera de alcance revisados en `spec.md` (P1 sigue `pendiente`); no resuelve pendientes de otras specs
- [X] T015 `**Estado**: cerrada` en `spec.md` y línea de cierre en su «Registro de cambios de la spec»

---

## Dependencias y orden

- **Base (fase 2)**: primero, para que `comprobar.py specs` no falle durante el resto
- **Historia 1 (fase 3)**: después de la base
- **Historia 2 (fase 4)**: después de T003 (prueba el mismo código); T006 usa la carpeta de T004 y T007 compara con T005
- **Fase 5**: después del primer cierre, al ver que `docs` contaba una spec cerrada menos; reabre T008, T013 y T015
- **Registro y cierre**: al final

### Paralelo

T001 y T003 cambian funciones distintas pero el mismo fichero (`comprobar.py`): no se marcan [P]. Las verificaciones dependen del código, así que todo va en orden.

## Estrategia

1. Fase 2 (T001–T002): la comprobación vuelve a OK en esta copia.
2. Historia 1 (T003–T005): el arreglo pedido. **Mínimo viable.**
3. Historia 2 (T006–T007): confirmar que no se ha apagado nada.
4. Registro y cierre (T007–T015).
5. Tras «pásalo»: paso 5 de `quickstart.md` en la carpeta principal real, como confirmación (lo esencial ya lo prueba T005).

## Notas

- Nada de commit ni push sin que lo pida el usuario; para pasarlo a main, regla `pasar-a-main.md`
- No toca Garmin ni Supabase (la generación de T009 solo lee)
