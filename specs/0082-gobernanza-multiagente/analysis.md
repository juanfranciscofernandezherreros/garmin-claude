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
