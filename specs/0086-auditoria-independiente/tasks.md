# Tareas: Auditoría independiente y revisión de implementaciones

**Entrada**: documentos de diseño de `specs/0086-auditoria-independiente/`

**Pruebas**: comprobaciones de `comprobar.py`; no se añaden pruebas duplicadas.

## Fase 1: Preparación

**Objetivo**: fijar el formato y los estados del proceso.

- [X] T001 Revisar `spec.md`, `plan.md`, `research.md`, `data-model.md` y `quickstart.md` y confirmar el alcance de implementación en `specs/0086-auditoria-independiente/`.
- [X] T002 [P] Documentar en `AGENTS.md` el rol de Codex como auditor independiente y el modo de solo lectura, manteniendo la separación de responsabilidades.
- [X] T003 [P] Definir en `specs/0086-auditoria-independiente/audit.md` la plantilla versionada de informe, sus estados y los tres veredictos.

---

## Fase 2: Base (bloquea las historias)

**Objetivo**: disponer de validación determinista y transferencia compatible.

- [X] T004 Implementar en `comprobar.py` el subcomando `auditoria` con validación de campos, veredicto, commit completo y estados de comprobaciones (FR-001, FR-004, FR-005, FR-012).
- [X] T005 Implementar en `comprobar.py` el rechazo determinista de informes cuyo `commit_auditado` no coincide con el commit objetivo (FR-007, SC-005).
- [X] T006 Añadir a `comprobar.py` la validación del límite de dos correcciones y una verificación final, sin ejecutar cambios en Git real (FR-010, SC-006).
- [X] T007 Documentar en `specs/0086-auditoria-independiente/quickstart.md` la compatibilidad del handoff existente de 0084 con los campos de auditoría, sin modificar la spec 0084 ni crear un segundo sistema de transferencia (FR-008, FR-009).
- [X] T008 [P] Añadir escenarios aislados de repositorio temporal a `comprobar.py` o sus pruebas existentes, garantizando que no modifican el repositorio original (FR-002, FR-013, SC-001, SC-008).

**Punto de control**: la validación rechaza commits obsoletos y bloquea P0/P1.

---

## Fase 3: Historia 1 - Auditoría independiente (Prioridad: P1)

**Objetivo**: permitir que Codex audite una implementación sin conocer la conversación previa.

**Prueba independiente**: ejecutar una auditoría sobre una copia aislada con un defecto deliberado y comprobar evidencia sin cambios en producción.

- [X] T009 [US1] Documentar en `specs/0086-auditoria-independiente/audit.md` la lista de artefactos y el diff que debe revisar Codex (FR-003, FR-015).
- [X] T010 [US1] Añadir en `comprobar.py` la clasificación de comprobaciones como superadas, fallidas u omitidas con motivo (FR-012, SC-004).
- [X] T011 [US1] Añadir un escenario de defecto deliberado y su resultado esperado en `specs/0086-auditoria-independiente/quickstart.md` (SC-001).
- [X] T012 [US1] Verificar que la auditoría en modo solo lectura no ejecuta `git switch`, `git reset`, `git push`, merge ni escritura fuera del informe (FR-002, SC-001).

**Punto de control**: una sesión nueva puede producir un informe reproducible y trazable.

---

## Fase 4: Historia 2 - Veredicto y bloqueo (Prioridad: P1)

**Objetivo**: clasificar hallazgos y decidir inequívocamente si el cambio puede continuar.

**Prueba independiente**: validar informes con P0/P1, con P2/P3 y sin hallazgos.

- [X] T013 [US2] Validar en `comprobar.py` los campos obligatorios de cada hallazgo: ID, gravedad, fichero/líneas, evidencia, impacto y resolución (FR-004, SC-002).
- [X] T014 [US2] Implementar en `comprobar.py` la regla P0/P1 → `BLOQUEADA` y P2/P3 aceptados → `APROBADA CON OBSERVACIONES` (FR-006, SC-003).
- [X] T015 [US2] Implementar en `comprobar.py` la regla sin hallazgos y CI aplicable correcto → `APROBADA` (FR-005, SC-004).
- [X] T016 [US2] Documentar en `docs/criterios.md` la correspondencia de FR/SC 0086 con las comprobaciones y veredictos reales (FR-003, FR-005, FR-006).

**Punto de control**: ningún hallazgo crítico o alto puede pasar a integración.

---

## Fase 5: Historia 3 - Corrección y reauditoría (Prioridad: P1)

**Objetivo**: transferir hallazgos a Claude Code y verificar las correcciones con límite de reintentos.

**Prueba independiente**: corregir un defecto en una copia aislada y auditar el nuevo commit.

- [X] T017 [US3] Documentar en `AGENTS.md` el ciclo Claude implementa → handoff → Codex audita → corrección → reauditoría (FR-009, FR-014).
- [X] T018 [US3] Añadir a `comprobar.py` la comprobación de que una corrección cambia el commit y requiere nuevo informe (FR-007, FR-009, SC-005).
- [X] T019 [US3] Añadir a `specs/0086-auditoria-independiente/quickstart.md` el escenario de corrección, reauditoría y auditoría obsoleta (SC-005, SC-006).
- [X] T020 [US3] Validar en `comprobar.py` que superar el límite de ciclos mantiene `BLOQUEADA` y exige decisión del propietario (FR-010, SC-006).

**Punto de control**: las correcciones quedan vinculadas a un nuevo commit y a una nueva verificación.

---

## Fase 6: Historia 4 - Auditoría proporcional al riesgo (Prioridad: P2)

**Objetivo**: seleccionar el nivel mínimo de revisión según el impacto del cambio.

**Prueba independiente**: clasificar un cambio menor, uno funcional y uno crítico.

- [X] T021 [US4] Definir en `specs/0086-auditoria-independiente/data-model.md` los valores y justificación de riesgo menor, funcional y crítico (FR-011).
- [X] T022 [US4] Implementar en `comprobar.py` la validación de la clasificación de riesgo y del nivel de auditoría exigido (FR-011, SC-007).
- [X] T023 [US4] Documentar en `docs/criterios.md` ejemplos de clasificación y su resultado, sin seleccionar modelos automáticamente (FR-011, FR-015).

**Punto de control**: los cambios triviales no reciben auditoría completa y los críticos sí.

---

## Fase 7: Registro y cierre

**Objetivo**: coherencia, documentación y transferencia verificable a Claude Code.

- [X] T024 Ejecutar `comprobar.py auditoria`, `ci`, `transferencia`, `git`, `specs`, `docs` y las comprobaciones aplicables; registrar por separado obligatorias superadas, fallidas y omitidas con su motivo (FR-003, FR-012, SC-007).
- [X] T025 Preparar `specs/0086-auditoria-independiente/handoff.md` para Claude Code con commit base, tareas autorizadas y comprobaciones ejecutadas.
- [X] T026 Actualizar `ARQUITECTURA.md` y `CHANGELOG.md` con los ficheros, proceso y verificaciones de la spec 0086.
- [X] T027 Actualizar `docs/fuente/historial.json` y ejecutar `python docs/generar.py` si las reglas documentales lo requieren.
- [ ] T028 Revisar pendientes fuera de alcance en `spec.md`, cerrar la spec y registrar el cierre solo después de verificar todas las tareas.

---

## Dependencias y orden

- Preparación: T001–T003.
- Base: T004–T008 después de la preparación.
- US1: T009–T012 después de la base.
- US2: T013–T016 después de T009–T012.
- US3: T017–T020 después de US2.
- US4: T021–T023 puede comenzar tras la base, pero se cierra después de US3.
- Registro y cierre: T024–T028 al final.

## Paralelización

- T002 y T003 pueden realizarse en paralelo.
- T008 puede realizarse en paralelo con T004–T007 si usa ficheros de pruebas separados.
- T021 y T023 pueden realizarse en paralelo con US3.

## Estrategia de implementación

Primero se entrega el MVP de auditoría y bloqueo (T004–T016), después el ciclo de corrección (T017–T020), y finalmente la clasificación proporcional y el cierre documental. Claude Code implementa y verifica; Codex audita y prepara la transferencia.
