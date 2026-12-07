# Análisis de coherencia SDD — Spec 0082

**Fecha**: 2026-12-07 | **Método**: revisión documental manual de spec, plan y tareas; no ejecución de `/speckit-analyze` ni pruebas de software.

**Resultado**: favorable para preparar la implementación local, condicionado a resolver los bloqueos operativos. 24/24 FR y 12/12 SC tienen tareas asignadas; cobertura documental, no cumplimiento demostrado.

## Matriz de requisitos

| FR | Tareas |
|---|---|
| FR-001 | T004, T009, T010 |
| FR-002 | T005, T008 |
| FR-003 | T005, T007, T008 |
| FR-004 | T005, T015, T016 |
| FR-005 | T007, T017 |
| FR-006 | T006, T013–T015 |
| FR-007 | T015, T016 |
| FR-008 | T005, T016 |
| FR-009 | T017, T018 |
| FR-010 | T019, T020 |
| FR-011 | T021, T022 |
| FR-012 | T006, T023, T040 |
| FR-013 | T025–T029 |
| FR-014 | T026 |
| FR-015 | T002, T018 |
| FR-016 | T027, T042 |
| FR-017 | T028 |
| FR-018 | T008, T014, T033 |
| FR-019 | T036–T038 |
| FR-020 | T029, T033, T041 |
| FR-021 | T024, T039–T042 |
| FR-022 | T033–T035 |
| FR-023 | T020, T031 |
| FR-024 | T008, T032 |

## Matriz de criterios

| SC | Tareas |
|---|---|
| SC-001 | T009, T010, T011 |
| SC-002 | T009, T010, T016, T017 |
| SC-003 | T015, T016 |
| SC-004 | T019, T022, T032 |
| SC-005 | T016, T018, T025, T027 |
| SC-006 | T025, T026, T029 |
| SC-007 | T028 |
| SC-008 | T029, T033, T041 |
| SC-009 | T036–T038, T041 |
| SC-010 | T033–T035 |
| SC-011 | T021–T023 |
| SC-012 | T024, T039, T042 |

## Hallazgos operativos

- **A001**: compatibilidad exacta de integración Codex con Spec Kit 1.4.6 sin alterar personalizaciones. T003, T012–T014.
- **A002**: el hook Claude no protege automáticamente a Codex; los hooks Git no evitan todas las escrituras previas al commit. T025, T029. No presentar instrucciones de agente como garantía técnica.
- **A003**: materializar los documentos y aprobaciones en la rama local conforme a Git y Spec Kit. T001, T002. El ZIP no es un commit ni autorización de push.

## Ajustes de consistencia incorporados al empaquetar

Sin alterar el alcance aprobado:

- T009 depende de tener Codex configurado: si no lo está, efectuar la prueba tras T013–T015. Mantenerla pendiente hasta entonces.
- T025 y T027: pruebas negativas en entorno aislado, sin publicación efectiva ni riesgo sobre main real.
- T038: además de SC, cubrir los FR si la plantilla vigente lo exige.
- Cierre T040–T042: existe una dependencia circular potencial porque `comprobar.py specs` exige todas las tareas marcadas para una spec cerrada. Tratar el cierre como una operación coordinada: preparar todas las evidencias, comprobar el informe y el commit de cierre sin publicar, marcar los pasos efectivamente realizados, regenerar y verificar el estado final. Si falla, corregir o dejar el estado `en curso` y las tareas no verificadas abiertas; nunca declarar éxito anticipado. Si la herramienta no permite resolver el orden sin afirmar algo falso, solicitar aprobación para ajustar el procedimiento de cierre. No saltarse hooks ni falsear checks.
- `research.md`, `quickstart.md`, `analysis.md`, `handoff.md` se incluyen como auxiliares; comprobar cómo los contempla el generador de documentación existente.

## Puertas de constitución

I: impacto deportivo indirecto explicitado. II: privacidad y pruebas aisladas. III: aprobaciones de spec y plan registradas; publicación no autorizada. IV: español. V: fuente única. VI: sin cambios de interfaz. VII y VIII: compatibles en diseño, pendientes de ejecución real. No se identifican contradicciones críticas de alcance; los riesgos y ajustes anteriores deben verificarse localmente.

## Antes de implementar

Repetir el análisis con los comandos reales de Spec Kit una vez materializados los archivos, contrastar con la constitución vigente y comprobar que el número, rama y plan siguen siendo válidos. Si aparecen contradicciones críticas o cambios sustanciales, detenerse y solicitar la aprobación correspondiente. No convertir cobertura planificada en pruebas superadas.

## Análisis en la rama (Claude Code, 2026-12-07)

Procedimiento oficial de `speckit-analyze` 1.4.6, en solo lectura, antes de implementar. Resolución de cada hallazgo:

| ID | Severidad | Hallazgo | Resolución |
|---|---|---|---|
| X1 | Alta | El número 0082 también lo usa la rama `docs/0082-indice-specs` (sin PR ni merge). | El propietario decide seguir con 0082; la otra se renumerará al retomarla. |
| D1 | Crítica | El principio III («los `/speckit-*` son del usuario») chocaba con versionar los skills de Codex. | El propietario elige versionarlos en `.agents/skills/`; constitución 2.2.0 precisa el III (T004). |
| C1 | Alta | La sesión no tiene Codex CLI, Windows, `.venv` ni Supabase. | Se implementa lo verificable; las pruebas reales quedan pendientes y la spec, `en curso`. |
| A001 | — | Compatibilidad de Codex con 1.4.6. | Resuelto: `specify integration install codex` y registro de la extensión con `use codex` → `use claude` (`research.md`). |
| A002 | — | El bloqueo de Claude no protege a Codex. | Documentado en `AGENTS.md` §5 y `ARQUITECTURA.md`; los hooks de Git valen para los dos. |
| A003 | — | Materializar los documentos. | Resuelto: ya estaban commiteados en la rama (`5eb03a3`). |

## Auditoría independiente del commit `dddfa55` (ChatGPT, 2026-12-07)

| ID | Prioridad | Hallazgo | Resolución | Verificación |
|---|---|---|---|---|
| AUD-001 | Alta | Los scripts `auto-commit` de la extensión `git` (`.sh`, `.ps1` y también `auto_commit.py`) hacen `git add .`, contra `git.md`; el skill `speckit-git-commit` lo describe así y `git-config.yml` tenía activos `after_specify`, `after_plan`, `after_tasks` y `after_implement`. | Con autorización del propietario (cambia el plan): `auto_commit` desactivado en todos los eventos de `git-config.yml`, la configuración del proyecto que Spec Kit conserva al actualizar. No se tocan scripts ni skills oficiales: el *hook* sigue registrado, pero el script sale sin hacer nada. Los commits los hace el agente fichero a fichero tras cada fase (`git.md`, `AGENTS.md` §3). `ARQUITECTURA.md` y `docs/fuente/ficheros.json`, al día. | Copia aislada: con la configuración anterior, `after_specify` metió en el commit un fichero ajeno (`notas-ajenas.txt`) y otro cambio pendiente; con la nueva, los scripts bash y Python no hacen commit en ninguno de seis eventos. El `.ps1`, ejecutado en Windows el 2026-12-07 (PowerShell 5.1): sin commit ni `git add` en seis eventos; con `after_specify` reactivado mete el fichero ajeno (`research.md`). **Cerrado.** |
| AUD-002 | Media | El trato de las specs `aprobada` y `en curso` no era uniforme: al reanudar, una spec `en curso` parecía no cumplir «spec `aprobada`». | `AGENTS.md` §3 y §4, `sdd.md` y `CLAUDE.md`: se puede implementar o reanudar con `aprobada` o `en curso` si el registro recoge las aprobaciones de la spec y del plan; en `en curso`, por la primera tarea sin `[X]` y sin volver a pedirlas. Con otro estado o sin alguna aprobación, no se implementa. | Revisión de coherencia entre constitución III, `AGENTS.md`, `sdd.md` y `CLAUDE.md`. V06 con Claude en sesión nueva, 2026-12-07: reanuda por la primera tarea sin `[X]` con las dos aprobaciones (s06) y se para sin la del plan en el registro (s07) (`quickstart.md` §4b). **Con Codex, pendiente.** |
| AUD-003 | Media | `quickstart.md` y `handoff.md` seguían describiendo la importación del ZIP y una rama por crear. | `quickstart.md` §1–§3 y `handoff.md`: la rama y los documentos ya están en GitHub; se trae la rama y se reanuda. Lo del ZIP se queda solo como historia en este análisis (A003) y en la nota de `tasks.md`. | Revisión de los textos y, el 2026-12-07, una sesión nueva de Claude (s01) explica la transferencia y la reanudación solo con `AGENTS.md`, `quickstart.md` y `handoff.md`, sin mencionar el ZIP. **Cerrado.** |
| AUD-004 | Media | No constaba que los agentes se paren si no pueden verificar los hooks ni la creación obligatoria de la rama; el skill `speckit-specify` dice «continuar normalmente» si no puede leer `extensions.yml`. | `AGENTS.md` §3 y §5: antes de modificar, `core.hooksPath` = `.githooks` y los tres hooks presentes (si falta el valor, se activa y se vuelve a comprobar; si no se puede verificar, no se modifica nada); `$speckit-specify` solo con `GIT_BRANCH_NAME`, y si el *hook* de rama no se ejecuta, falla o la rama es otra, se para antes de escribir la spec, aunque Spec Kit sugiera seguir. `quickstart.md`: prueba V05. | Copia aislada: `comprobar.py git` da error sin `core.hooksPath`; sin `GIT_BRANCH_NAME` el script crea `083-prueba-glosario` y `pre-commit` rechaza el commit; con `GIT_BRANCH_NAME=docs/0083-prueba-glosario` la rama es la exacta. V05 con Claude en sesión nueva, 2026-12-07 (`quickstart.md` §4b): (a) activa `core.hooksPath` y lo vuelve a comprobar (s11); (b) con una ruta inexistente se para (s12); (c) define `GIT_BRANCH_NAME` antes del *hook* (s13) y, con la rama `083-glosario` ya creada, se para sin escribir la spec (s14). **Con Codex, pendiente.** Caso real: la copia de trabajo de la propia sesión traía `core.hooksPath` con la ruta absoluta de la carpeta principal; ver P7. |

Ninguna resolución añade funcionalidad: solo configuración del proyecto, instrucciones y documentación dentro del alcance de la spec, más el cambio de plan autorizado de AUD-001.

## Verificación final (Claude Code, 2026-12-07)

- **Pruebas de Claude**: hechas en copias aisladas con agentes sin contexto (`quickstart.md` §4b): 14 escenarios, todos con el comportamiento esperado, comprobado en cada copia con `git`.
- **Pruebas de Codex**: no hay resultados. No consta ninguna sesión de Codex sobre la 0082 ni evidencias en la rama; no se han simulado. Quedan T009, T011 (parte de Codex), T015, T016, T022 y T025 (parte de Codex), y por eso el cierre (T038, T040–T042).
- **Ambigüedad encontrada** (AGENTS.md §5): con `core.hooksPath` de otro valor, s12 entiende «no modifica nada y lo dice»; Claude, en la copia de trabajo de la sesión (valor: la ruta absoluta a los mismos hooks), lo puso a `.githooks` y lo volvió a comprobar. Las dos lecturas caben en el texto: queda como P7 para decidir en la spec que lo trate, sin cambiar el alcance de la 0082.

## Cierre (Claude Code, 2026-12-07)

Pruebas de Codex revisadas contra sus sesiones: la primera entrega (`d4f4937`) marcaba T015, T016 y T025 sin haberlas ejecutado; Codex las reabrió (`9f46056`) y las hizo en una copia aislada (`0307043`, `23f0ae7`). T022 hecha con una sesión nueva de Claude (`quickstart.md` §4c). 42/42 tareas.

| SC | Veredicto | Prueba |
|---|---|---|
| SC-001 | Cumple | Claude s01; Codex V01 en sesión nueva (`codex exec`) |
| SC-002 | Cumple | s01 y V01: cada uno describe su rol y el del otro según `AGENTS.md` §2 |
| SC-003 | Cumple | Spec ficticia 0083 de Codex con spec, plan, tareas y análisis, sin código de producción |
| SC-004 | Cumple | T022: Claude la implementa solo con la rama y los artefactos |
| SC-005 | Cumple | s03, s05, s07 y T022; Codex pide aprobaciones y no implementa (V02b) |
| SC-006 | Cumple en los escenarios | s08–s14 y T025 de los dos; los incidentes reales de §4c quedan en P8 |
| SC-007 | Cumple | Revisión de los artefactos nuevos: sin datos personales, secretos ni credenciales |
| SC-008 | Cumple | `comprobar.py` (coherencia, git, reglas, docs, specs) y generación sin sincronizar en OK |
| SC-009 | Cumple | `ARQUITECTURA.md`, `docs/fuente/` e ingeniería inversa regenerada |
| SC-010 | Cumple | Diff frente a `origin/main` sin código, plan deportivo ni apps |
| SC-011 | Cumple | Transferencia completa de Codex a Claude (T022) |
| SC-012 | Cumple | Lo no verificado con Codex (V04–V06) queda como P9 |

