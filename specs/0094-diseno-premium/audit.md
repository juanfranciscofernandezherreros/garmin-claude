# Informe de auditoría 0094

- **Spec**: 0094-diseno-premium
- **Commit auditado**: 350bb48a55803aa7507a7d64f2110590bdbde7a3
- **Commit anterior**: 83baa3ead1705d12a1a96a63bf9577b3605e22d5
- **Auditor**: Codex
- **Estado**: corregir
- **Riesgo**: funcional
- **Justificación del riesgo**: cambios del frontend para accesibilidad; el riesgo principal es que una experiencia incompatible con lector de pantalla quede declarada como verificada sin evidencia concreta.
- **Nivel de auditoría**: independiente
- **Veredicto**: BLOQUEADA
- **Ciclos de corrección**: 1
- **Verificación final**: no
- **CI**: el propietario declara que Claude ejecutó `comprobar.py ci` con 18/18 comprobaciones obligatorias superadas. Codex no lo ejecutó ni verificó el registro; el handoff versionado en el commit auditado afirma que no se ejecutó.
- **Fecha**: 2026-12-09

## Qué revisa el auditor

En una sesión independiente y de solo lectura se comprobaron el estado limpio, la rama `fix/0094-auditoria-accesibilidad`, el commit objetivo y los hooks activos; se leyó y validó el handoff; se revisaron la auditoría anterior, spec, tareas, `informe-final.md`, evidencia técnica y JSON del árbol de accesibilidad. También se revisaron los scripts reproducibles y el diff de `frontend/src/` y `frontend/tests/e2e/accesibilidad-manual.spec.ts` entre `83baa3e` y el commit auditado. No se modificó código de producto ni se ejecutaron scripts que escriben evidencia. No se leyeron `.env`, `.garmin_tokens`, `data/` ni datos de servicios reales.

El handoff actual está dirigido a Codex, en estado `verificación`, y el checker de transferencia termina en OK. La implementación original ya está integrada en `main`, como documenta el handoff y señaló la auditoría anterior; este informe audita la corrección del primer ciclo, que sigue sin publicar. Esta revisión no revierte ni autoriza integración alguna.

La evidencia técnica documenta teclado, foco, regiones y nombres, gráficas, movimiento reducido, reflujo, objetivos táctiles y diálogo con fixtures. El diff observado implementa los cambios correspondientes: encabezados h2 en KPI y Agenda, devolución de foco y `aria-modal` en Drawer, `main` enfocable, anillo para campos y áreas táctiles de 24 px en Hoy y Marcas. La nueva prueba Playwright comprueba jerarquía de encabezados y flujo básico del diálogo. Estos artefactos acreditan revisión técnica del navegador; por su propio alcance no acreditan el comportamiento anunciado por un lector de pantalla real.

## Comprobaciones

| Comprobación | Obligatoria | Resultado | Motivo |
|---|---|---|---|
| ci | sí | superada | Declaración posterior del propietario: Claude ejecutó `comprobar.py ci`, 18/18 obligatorias en OK. Codex no la ejecutó ni verificó el registro; el handoff versionado dice que no se ejecutó. La discrepancia queda documentada en A-03. |
| transferencia | no | superada | `C:\Develop\garmin-claude\.venv\Scripts\python.exe comprobar.py transferencia specs/0094-diseno-premium/handoff.md`: OK desde la copia de trabajo correcta. |
| diff_y_artefactos | no | superada | Revisados handoff, auditoría anterior, spec, tareas, informe final, evidencia, JSON y diff solicitado. El alcance del diff está limitado a siete archivos de producto y la prueba de accesibilidad manual. |
| evidencia_accesibilidad | no | superada | Los datos versionados son consistentes con los cambios observados y cubren la revisión técnica del navegador; no se regeneraron porque los scripts escriben JSON y el auditor solo puede escribir `audit.md`. |
| reproducibilidad_accesibilidad | no | omitida | Se inspeccionaron `revision-accesibilidad.mjs` y `arbol-accesibilidad.mjs`; no se ejecutaron porque escriben evidencia fuera del único archivo autorizado para el auditor. |
| pruebas_frontend | no | omitida | El handoff declara typecheck, lint, formato, 106 pruebas, 44 e2e, build y build offline. Se registran como declaradas por Claude, no como ejecutadas o verificadas por Codex. |
| accesibilidad_manual | sí | omitida | El propietario confirma que probó un lector real, pero no constan resultados para los puntos del guion. No se puede verificar la experiencia ni considerar satisfecha la revisión documentada que exige FR-016 y SC-010. |
| coherencia_documental | no | fallida | `spec.md` marca P6 hecho y `tasks.md` marca T040 `[X]`; `informe-final.md` todavía dice que el lector real está pendiente y que no se ejecutó. |
| comprobar_auditoria | no | fallida | Exit 1: bloqueo por accesibilidad manual obligatoria omitida y hallazgos A-01 P1 y A-02 P2 abiertos. |

## Hallazgos

| ID | Gravedad | Fichero y líneas | Descripción | Evidencia | Impacto | Resolución | Estado |
|---|---|---|---|---|---|---|---|
| A-01 | P1 | `specs/0094-diseno-premium/spec.md:162,190,210`; `tasks.md:130`; `evidencias/accesibilidad.md` | T040/P6 se dan por completadas basándose en una confirmación general del propietario, sin resultados para los puntos de la revisión con lector de pantalla. Esa confirmación acredita que hubo una prueba, pero no que los requisitos se comprobaron ni cuál fue su resultado. | FR-016 y SC-010 incluyen expresamente lector de pantalla y revisión manual documentada. El guion de `evidencias/accesibilidad.md` enumera cinco comprobaciones concretas; la evidencia dice que el propietario confirma la prueba «sin detallar el resultado de cada punto» y que el árbol del navegador no sustituye a un lector real. | Se conserva un criterio de aceptación obligatorio sin resultado verificable; T040 y P6 no pueden cerrarse todavía. | Registrar en `evidencias/accesibilidad.md` el resultado observado de cada punto del guion (o los fallos encontrados y su resolución), actualizar el estado de T040/P6 de forma coherente y volver a solicitar auditoría. | abierto |
| A-02 | P2 | `specs/0094-diseno-premium/spec.md:190,210`; `tasks.md:130`; `informe-final.md:3,21,26-27` | La documentación tiene estados incompatibles: spec y tareas afirman que lector real y T040 están completos, pero el informe final conserva P6 como pendiente y dice que el lector no se ejecutó. | Comparación de los tres artefactos versionados en el commit auditado. | El registro de cierre no refleja un estado único y verificable de la aceptación de accesibilidad. | Tras documentar el resultado real de la revisión, alinear el informe final con spec y tareas, sin presentar pruebas no realizadas como superadas. | abierto |
| A-03 | P2 | `specs/0094-diseno-premium/handoff.md:14`; este informe, campos CI y comprobaciones | El resultado de CI que declara ahora el propietario contradice el handoff versionado, que indica que `comprobar.py ci` no se ejecutó. Se conserva el dato nuevo como declaración, no como prueba ejecutada por Codex. | El propietario informa que Claude obtuvo 18/18 comprobaciones obligatorias en OK; el handoff del commit auditado niega que se ejecutara. No se aportó salida versionada ni se repitió la comprobación en esta auditoría. | El estado de CI no puede rastrearse de forma coherente desde la transferencia versionada, aunque la declaración recibida indique que pasó. | En el siguiente handoff, registrar el resultado de CI y su salida verificable; mantener la distinción entre ejecución declarada y verificación independiente. | abierto |

## Veredicto

`BLOQUEADA`: la confirmación general del propietario de que probó un lector real el 2026-12-09 **no basta para cerrar T040 ni P6**. FR-016 exige que la experiencia incluya lector de pantalla y SC-010 exige que la revisión manual quede documentada; no se exige que Codex repita la prueba, pero sí que el informe versionado indique sus resultados concretos. Los datos del navegador y la prueba Playwright no sustituyen esa evidencia. Además, `informe-final.md` contradice el estado de spec y tareas. El propietario declara ahora que Claude ejecutó CI con 18/18 obligatorias en OK; el handoff versionado dice que CI no se ejecutó y Codex no verificó la declaración. El handoff y su checker están en OK. Las pruebas del frontend constan como declaraciones, no como verificaciones de este auditor.

`C:\Develop\garmin-claude\.venv\Scripts\python.exe comprobar.py auditoria specs/0094-diseno-premium/audit.md` se ejecutó desde esta copia de trabajo: exit 1. El formato y la vigencia se reconocieron; el checker impide integrar por accesibilidad manual obligatoria omitida y por A-01 P1 y A-02 P2 abiertos. No se autoriza ni solicita publicar o integrar la corrección.
