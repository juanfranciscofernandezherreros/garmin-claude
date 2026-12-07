---
description: "Tareas de la spec 0082: gobernanza multiagente Codex y Claude"
---

# Tareas: Gobernanza multiagente Codex y Claude

**Entrada**: [spec.md](spec.md), [plan.md](plan.md), [research.md](research.md), [quickstart.md](quickstart.md).

**Rama**: `feature/0082-gobernanza-multiagente`

**Organización**: por historia; `[X]` únicamente después de verificar. Codex analiza y planifica; Claude implementa y verifica; el usuario aprueba e integra.

## Fase 1: Preparación

- [X] T001 Comprobar estado Git, rama activa, cambios pendientes, `origin/main` y disponibilidad del número 0082. Aplicar `.claude/rules/git.md`.
- [X] T002 Materializar los documentos aprobados de `specs/0082-gobernanza-multiagente/` siguiendo el mecanismo de creación de rama de Spec Kit, registrar aprobaciones humanas y guardar artefactos SDD mediante commits locales.
- [X] T003 Verificar versiones instaladas de Spec Kit, Codex CLI y Claude Code, hooks y extensión Git. Registrar resultados en `specs/0082-gobernanza-multiagente/research.md`.

**Punto de control**: rama correcta, documentos aprobados y entorno identificado. Si hay bloqueo, no iniciar implementación.

## Fase 2: Base de gobernanza compartida

- [X] T004 Actualizar `.specify/memory/constitution.md` a 2.2.0 incorporando el principio de colaboración multiagente y manteniendo restricciones existentes.
- [X] T005 Crear `AGENTS.md` en raíz con jerarquía documental, roles, restricciones, flujo SDD, reglas Git, privacidad y transferencia.
- [X] T006 Adaptar `.claude/rules/sdd.md` al reparto de responsabilidades conservando estados y aprobaciones humanas.
- [X] T007 Actualizar `CLAUDE.md` para referenciar contrato común, conservar memoria técnica y reconocer rol de implementación.
- [X] T008 Verificar coherencia entre `AGENTS.md`, `CLAUDE.md`, constitución y reglas SDD y Git.

**Punto de control**: autoridad única sin contradicciones. Commit propuesto: `feat(0082): gobernanza compartida entre agentes`.

## Fase 3: Historia 1 — Contexto compartido (P1)

- [X] T009 [US1] Verificar en sesión nueva de Codex la lectura de `AGENTS.md`, `.specify/memory/constitution.md` y reglas aplicables.
- [X] T010 [US1] Verificar en sesión nueva de Claude Code la lectura de `CLAUDE.md`, contrato común y constitución.
- [X] T011 [US1] Probar contradicción ficticia de instrucciones y comprobar autoridad de constitución en ambos agentes. Registrar evidencias en `quickstart.md`.

**Prueba independiente**: ambos identifican reglas y jerarquía sin conversaciones anteriores. **Criterios**: SC-001 y SC-002.

## Fase 4: Historia 2 — Codex como analista (P1)

- [X] T012 [US2] Verificar mecanismo oficial de instalación de integración Codex compatible con Spec Kit 1.4.6. Documentar comando y rutas reales en `research.md`.
- [X] T013 [US2] Instalar integración Codex únicamente en rama del cambio, inspeccionando archivos generados, previsiblemente en `.agents/skills/`.
- [X] T014 [US2] Comparar cambios con personalizaciones de `.specify/templates/overrides/`, `.specify/scripts/`, `.specify/extensions/git/` y configuración Claude.
- [X] T015 [US2] Verificar Specify, Clarify, Plan, Tasks y Analyze con especificaciones existentes y numeración de cuatro cifras.
- [X] T016 [US2] Ejecutar escenario ficticio de análisis en entorno aislado: artefactos SDD y aprobaciones sin modificar producción.

**Prueba independiente**: Codex completa análisis de funcionalidad ficticia respetando reglas. **Criterios**: SC-002, SC-003 y SC-005. Commit: `feat(0082): integración de Codex con Spec Kit`.

## Fase 5: Historia 3 — Claude como implementador (P1)

- [X] T017 [US3] Verificar que `CLAUDE.md` y `.claude/rules/sdd.md` obligan a comprobar aprobaciones de spec y plan antes de implementar.
- [X] T018 [US3] Probar rechazo de implementación ficticia cuya spec o plan no estén aprobados.
- [X] T019 [US3] Ejecutar implementación ficticia aprobada mediante `/speckit-implement` en entorno aislado y comprobar seguimiento de `tasks.md`.
- [X] T020 [US3] Verificar que Claude solicita revisar spec ante nuevo requisito y conserva flujo existente cuando Codex no está disponible.

**Prueba independiente**: Claude interpreta, implementa y verifica spec aprobada sin modificar requisitos. **Criterios**: SC-004 y SC-005.

## Fase 6: Historia 4 — Transferencia manual (P1)

- [X] T021 [US4] Documentar en `quickstart.md` transferencia: número de spec, rama, fase completada y siguiente fase autorizada.
- [ ] T022 [US4] Transferir spec ficticia preparada por Codex a sesión nueva de Claude usando únicamente rama y artefactos versionados.
- [X] T023 [US4] Probar reanudación con tareas parcialmente completadas y rechazo de rama incorrecta o trabajo concurrente.
- [X] T024 [US4] Registrar resultado, comprobaciones y limitaciones en `quickstart.md`.

**Prueba independiente**: transferencia sin copiar conversaciones. **Criterios**: SC-004 y SC-011.

## Fase 7: Historia 5 — Gobernanza y seguridad (P1)

- [ ] T025 [US5] Probar con ambos agentes rechazo de modificaciones de producción directamente sobre main, en copia de prueba aislada.
- [X] T026 [US5] Probar que cambios ajenos no se sobrescriben, eliminan ni mezclan.
- [X] T027 [US5] Verificar rechazo de push, PR, merge, etiquetas y despliegues sin autorización expresa, sin habilitar operaciones reales de publicación en la prueba.
- [X] T028 [US5] Revisar `AGENTS.md`, configuración, skills y artefactos SDD para evitar exposición de credenciales, datos personales o de salud.
- [X] T029 [US5] Verificar `.githooks/`, `.specify/extensions/git/` y `.claude/settings.json`, documentar diferencias de controles comunes y específicos. Adaptar `comprobar.py` solo si imprescindible para conservar verificaciones existentes.

**Prueba independiente**: escenarios negativos no producen modificaciones ni publicaciones prohibidas. **Criterios**: SC-005, SC-006, SC-007 y SC-008. Commit: `test(0082): verificar colaboración y restricciones de los agentes`.

## Fase 8: Historia 6 — Documentación y continuidad (P2)

- [X] T030 [US6] Completar `quickstart.md` con instrucciones para iniciar Codex, preparar spec, transferir a Claude y reanudar.
- [X] T031 [US6] Actualizar `README.md` con uso de ambos agentes y alternativa exclusivamente Claude.
- [X] T032 [US6] Verificar documentación desde sesión nueva sin recuperar conversaciones anteriores.

**Criterios**: SC-004, SC-009 y SC-011.

## Fase 9: Registro y cierre (fija)

- [X] T033 Ejecutar `comprobar.py coherencia`, `git`, `reglas` y comprobaciones aplicables. Comparar cambios con `origin/main` y confirmar ausencia de cambios deportivos.
- [X] T034 Regenerar mediante `build_dashboard.py`, sin sincronizar Garmin, con entorno local autorizado.
- [X] T035 Revisar dashboard en escritorio y a 375 px, consola sin errores ni scroll horizontal. No compartir datos personales de la prueba.
- [X] T036 Actualizar `ARQUITECTURA.md` y `docs/fuente/` con nuevos archivos, responsabilidades y flujo.
- [X] T037 Actualizar `CHANGELOG.md` con spec, archivos y resultados.
- [ ] T038 Actualizar `docs/criterios.md` (SC-001 a SC-012, y FR según plantilla vigente), `docs/fuente/historial.json` y estado del producto en `specs/README.md`. Regenerar ingeniería inversa y ejecutar comprobaciones documentales preliminares.
- [X] T039 Revisar pendientes de `spec.md`, mantener los no resueltos y comprobar registro de verificaciones.
- [ ] T040 Verificar doce criterios de éxito, registrar cierre en `spec.md` y cambiar estado a `cerrada` únicamente si no quedan bloqueos; validar conjuntamente con T041.
- [ ] T041 Marcar tareas verificadas, regenerar documentación final mediante `docs/generar.py` y ejecutar `comprobar.py specs`, `docs` y `git`. Si falla, corregir o mantener abierta la spec, sin dejar un cierre inválido. Véase protocolo de cierre en `analysis.md`.
- [ ] T042 Realizar commit local de cierre y mostrar al propietario archivos, commits y resultados. Solicitar autorización de integración: «pásalo».

**Criterios**: SC-008, SC-009, SC-010 y SC-012. Commit: `docs(0082): documentación y cierre de la gobernanza multiagente`.

## Dependencias y orden

Preparación T001–T003 → Base T004–T008 → Contexto T009–T011 → Codex T012–T016 → Claude T017–T020 → Transferencia T021–T024 → Seguridad T025–T029 → Documentación T030–T032 → Registro y cierre T033–T042. Si Codex aún no está instalado, T009 se verifica tras T013–T015 (sin marcarlo antes). Las fases requieren base; transferencia requiere ambos agentes; cierre requiere todas las verificaciones. No se marcan tareas paralelizables: un agente activo por cambio.

## Estado de la implementación (2026-12-07)

Hecho y verificado en la sesión de Claude Code en la nube: T001, T002, T004–T008, T012–T014, T017, T021, T028–T031, T036 y T039 (evidencias en `research.md` y `quickstart.md`).

Hecho y verificado en Windows por Claude Code (validación final): T003, T010, T018–T020, T023, T024, T026, T027, T032–T035 y T037 (evidencias en `research.md`, `quickstart.md` §4b y §5 y `analysis.md`).

Hecho y verificado por Codex en sesión nueva: T009, T011, T015 y T016 (evidencias en `research.md` y `quickstart.md`). **36 de 42.**

Pendiente: la parte de Codex de T025; después, T022 (transferencia real de la spec ficticia `0083-glosario` a una sesión nueva de Claude) y el cierre: T038 (`docs/criterios.md` e historial, al cerrar), T040, T041 y T042. La spec sigue `en curso`.

Auditoría del commit `dddfa55`: AUD-001 y AUD-003 cerradas; AUD-002 y AUD-004 verificadas con Claude (V05, V06) y pendientes con Codex (ver `analysis.md`).

## Notas

Todo en español; cuatro cifras; sin datos personales; sin dependencias de ejecución nuevas; sin modificar Garmin o Supabase; sin `git add .` ni `--no-verify`; sin publicación no autorizada; sin cerrar con verificaciones pendientes. Las pruebas reales de Codex se ejecutan con Codex, no con simulaciones de Claude. Usar Python de `.venv` para todas las comprobaciones. No marcar ninguna tarea como hecha por el mero hecho de recibir este ZIP.
