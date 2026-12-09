---

description: "Plantilla de tareas de garmin-claude (spec 0076)"
---

# Tareas: [NOMBRE DEL CAMBIO]

**Entrada**: documentos de diseño de `specs/[NNNN-nombre-corto]/`

**Requisitos previos**: plan.md (obligatorio), spec.md (obligatorio, por las historias), research.md, data-model.md, contracts/

**Pruebas**: las comprobaciones de `comprobar.py` y la revisión en el navegador son obligatorias (constitución). Pruebas nuevas en `comprobar.py` solo si la spec las pide o el cambio se puede comprobar solo.

**Organización**: las tareas se agrupan por historia de usuario para poder hacerlas y probarlas por separado. Se marcan `[X]` solo después de verificarlas.

## Formato: `[ID] [P?] [Historia] Descripción`

- **[P]**: se puede hacer en paralelo (otros ficheros, sin dependencias)
- **[Historia]**: a qué historia pertenece (US1, US2…)
- Con la ruta exacta del fichero en la descripción
- Si resuelve un pendiente de una spec antigua, cítalo como `NNNN/Bn` y, al marcarla `[X]`, pon ese ítem en `hecho (spec NNNN, Tnnn)` en su `backlog.md` (lo comprueba `comprobar.py specs`)

<!--
  ============================================================================
  IMPORTANTE: las tareas de abajo son EJEMPLOS. /speckit-tasks las sustituye por las reales a partir de:
  - las historias de spec.md (con su prioridad P1, P2…)
  - el plan (plan.md), data-model.md y contracts/
  NO dejes estos ejemplos en tasks.md. La última fase («Registro y cierre») es FIJA: se conserva siempre.
  ============================================================================
-->

## Fase 1: Preparación

**Objetivo**: lo que necesitan todas las historias

- [ ] T001 [Preparación concreta, con ruta]

---

## Fase 2: Base (bloquea las historias)

**Objetivo**: lo que tiene que estar antes de cualquier historia

- [ ] T002 [P] [Base concreta, con ruta]

**Punto de control**: base lista; empiezan las historias

---

## Fase 3: Historia 1 - [Título] (Prioridad: P1) 🎯 Mínimo viable

**Objetivo**: [qué entrega]

**Prueba independiente**: [cómo se comprueba sola]

- [ ] T003 [P] [US1] [Cambio en ui/….js]
- [ ] T004 [US1] [Cambio en backend/app/services/…] (depende de T003)
- [ ] T005 [US1] [Si cambia una tarjeta: actualizar su prueba de Vitest y la de Playwright]

**Punto de control**: la historia 1 funciona y se puede comprobar sola

---

## Fase 4: Historia 2 - [Título] (Prioridad: P2)

**Objetivo**: [qué entrega]

**Prueba independiente**: [cómo se comprueba sola]

- [ ] T006 [US2] [Cambio con ruta]

**Punto de control**: las historias 1 y 2 funcionan cada una por su lado

---

[Más fases de historia si hacen falta, con el mismo patrón]

---

## Fase N: Registro y cierre (fija)

**Objetivo**: proceso SDD y coherencia (reglas `sdd.md` y `coherencia.md`)

- [ ] TXXX `comprobar.py coherencia` y las comprobaciones que toque el cambio, en OK
- [ ] TXXX Pasar `comprobar.py ci` y las pruebas de `frontend/` con todo en OK, **sin sincronizar Garmin**
- [ ] TXXX Revisar en el navegador las pestañas afectadas, en escritorio y a 375 px: consola sin errores y sin scroll horizontal
- [ ] TXXX `ARQUITECTURA.md` (y el README si cambia el uso) con cada fichero, función, pestaña o tarea nueva
- [ ] TXXX `CHANGELOG.md`: entrada con la spec, ficheros y verificación
- [ ] TXXX `docs/criterios.md` (una fila por `SC-`/`FR-` con veredicto y prueba), `docs/fuente/historial.json` y `python docs/generar.py`; `comprobar.py specs` y `docs` en OK
- [ ] TXXX Pendientes fuera de alcance revisados en spec.md; los `NNNN/Bn` resueltos, en `hecho` en su backlog de origen
- [ ] TXXX `**Estado**: cerrada` en spec.md y línea de cierre en su «Registro de cambios de la spec»

---

## Dependencias y orden

- **Preparación (fase 1)**: sin dependencias
- **Base (fase 2)**: después de la preparación; bloquea todas las historias
- **Historias (fase 3+)**: después de la base, en orden de prioridad (P1 → P2 → P3) o en paralelo si no comparten ficheros
- **Registro y cierre**: al final, con todas las historias hechas

## Notas

- [P] = otros ficheros, sin dependencias
- La etiqueta de historia sirve para seguir cada tarea hasta su historia
- Commits en la rama del cambio al terminar cada fase, con Conventional Commits (regla `git.md`); push, PR y merge solo con el «pásalo» (regla `pasar-a-main.md`)
- Nada en Garmin Connect sin confirmación (`--ejecutar`)
- Evitar: tareas vagas, dos tareas en el mismo fichero marcadas [P], dependencias entre historias que rompan su independencia
