# Informe de auditoría (plantilla)

Plantilla de la spec 0086. Para auditar la spec NNNN, copia este fichero a `specs/NNNN-nombre/audit.md`, sustituye los huecos `<…>` y valídalo con `comprobar.py auditoria specs/NNNN-nombre/audit.md`. Sin completar no vale: el validador la rechaza.

- **Spec**: <NNNN-nombre>
- **Commit auditado**: <hash completo de 40 caracteres>
- **Commit anterior**: <ninguno, o el hash completo auditado antes de la última corrección>
- **Auditor**: <Codex>
- **Estado**: <preparada, en curso, corregir, verificada o cerrada>
- **Riesgo**: <menor, funcional o crítico>
- **Justificación del riesgo**: <por qué>
- **Nivel de auditoría**: <automática o independiente>
- **Veredicto**: <APROBADA, APROBADA CON OBSERVACIONES o BLOQUEADA>
- **Ciclos de corrección**: <0, 1 o 2>
- **Verificación final**: <no o sí>
- **CI**: <enlace o referencia de la ejecución>
- **Fecha**: <AAAA-MM-DD>

## Qué revisa el auditor

En una sesión nueva, en solo lectura y sin la conversación de la implementación:

| Qué leer | Para comprobar |
|---|---|
| `handoff.md` de la spec | rama, commit base, tareas autorizadas y comprobaciones declaradas |
| `spec.md`, `plan.md`, `tasks.md` y su análisis | requisitos funcionales, criterios de aceptación, alcance y que las tareas marcadas estén hechas |
| `git log --oneline origin/main..<commit>` y `git diff origin/main...<commit>` | calidad, regresiones, arquitectura, dependencias, pruebas y cambios fuera de alcance |
| Constitución, `AGENTS.md` y `.claude/rules/` | seguridad, privacidad, reglas Git y documentación del cambio |
| Resultado de CI de ese commit | qué se superó, qué falló y qué se omitió, con su motivo |

Comandos permitidos: los que solo leen (`git status`, `log`, `diff`, `show`, `rev-parse`). Las pruebas se ejecutan en una copia temporal aislada, nunca en la copia de trabajo. No se usan `git switch`, `reset`, `checkout`, `commit` de código, `push`, merge ni etiquetas. Lo único que escribe es `audit.md`.

La salida es estructurada (campos y dos tablas) para que una futura herramienta pueda leer el veredicto y los hallazgos; no hay orquestador.

## Comprobaciones

Resultado: `superada`, `fallida` u `omitida` (con motivo). La fila `ci` es obligatoria.

| Comprobación | Obligatoria | Resultado | Motivo |
|---|---|---|---|
| ci | sí | <resultado> | |

## Hallazgos

Gravedad: P0, P1, P2 o P3. Estado: `abierto`, `corregido` o `aceptado` (aceptado: el propietario aplaza un P2 o P3). Sin hallazgos, la tabla queda vacía: no se inventa ninguno. Sin evidencia reproducible no es un hallazgo.

| ID | Gravedad | Fichero y líneas | Descripción | Evidencia | Impacto | Resolución | Estado |
|---|---|---|---|---|---|---|---|

## Veredicto

| Situación | Veredicto |
|---|---|
| P0 o P1 sin corregir, P2 o P3 sin aceptar, o una comprobación obligatoria fallida u omitida | `BLOQUEADA` |
| Solo P2 o P3 aceptados por el propietario (además de los corregidos) y CI correcto | `APROBADA CON OBSERVACIONES` |
| Sin hallazgos pendientes y CI correcto | `APROBADA` |

Estado y veredicto van juntos: `corregir` con `BLOQUEADA`; `verificada` o `cerrada` con una aprobación.
